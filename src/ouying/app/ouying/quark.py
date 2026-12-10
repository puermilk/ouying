"""夸克网盘客户端 —— 纯 Python 标准库。

只实现「验证账号 / 读分享 / 建目录 / 转存 / 回读」这条链路；
Cookie 只在本机内存和 settings.json 里，不写日志、不进安装包。
"""

from __future__ import annotations

import json
import random
import re
import ssl
import sys
import time
import urllib.parse
import uuid
from datetime import datetime
from http.cookiejar import CookieJar
from urllib.error import HTTPError, URLError
from urllib.request import HTTPCookieProcessor, Request, build_opener, urlopen

DRIVE_BASE = "https://drive-pc.quark.cn"
ACCOUNT_URL = "https://pan.quark.cn/account/info"
QR_TOKEN_URL = "https://uop.quark.cn/cas/ajax/getTokenForQrcodeLogin"
QR_POLL_URL = "https://uop.quark.cn/cas/ajax/getServiceTicketByQrcodeToken"
QR_PAYLOAD = "https://su.quark.cn/4_eMHBJ"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) quark-cloud-drive/3.14.2 Chrome/112.0.5615.165 "
    "Electron/24.1.3.8 Safari/537.36 Channel/pckk_other_ch"
)
MAX_BYTES = 4 * 1024 * 1024


class QuarkError(Exception):
    def __init__(self, message: str, code=None, status=None):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status = status


class QuarkAuthError(QuarkError):
    """Cookie 无效 / 未登录。"""


class QuarkShareError(QuarkError):
    """分享失效、需要提取码、为空。"""


class QuarkSpaceError(QuarkError):
    """空间不足。"""


class QuarkClient:
    def __init__(self, cookie: str, timeout: float = 25,
                 drive_base: str = DRIVE_BASE, account_url: str = ACCOUNT_URL):
        self.cookie = (cookie or "").strip()
        self.timeout = timeout
        self.drive_base = drive_base.rstrip("/")
        self.account_url = account_url

    # ── 底层请求 ────────────────────────────────────────────

    def _headers(self) -> dict:
        return {
            "cookie": self.cookie,
            "content-type": "application/json",
            "user-agent": UA,
            "accept": "application/json, text/plain, */*",
            "origin": "https://pan.quark.cn",
            "referer": "https://pan.quark.cn/",
            "accept-encoding": "identity",
        }

    def _request(self, method: str, path: str, params: dict | None = None,
                 body: dict | None = None, timeout: float | None = None,
                 allow_any: bool = False) -> dict:
        url = path if path.startswith("http") else self.drive_base + path
        if params:
            url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
        data = None
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        req = Request(url, data=data, method=method, headers=self._headers())
        try:
            with urlopen(req, timeout=timeout or self.timeout,
                         context=ssl.create_default_context()) as resp:
                raw = resp.read(MAX_BYTES)
                payload = json.loads(raw.decode("utf-8", "replace"))
        except HTTPError as e:
            raw = e.read(MAX_BYTES)
            try:
                payload = json.loads(raw.decode("utf-8", "replace"))
            except ValueError:
                payload = {}
            msg = payload.get("message") or payload.get("msg") or ("HTTP %s" % e.code)
            raise self._map_error(msg, payload.get("code"), e.code) from e
        except (URLError, TimeoutError, OSError) as e:
            raise QuarkError("连接夸克失败：%s" % e) from e
        except ValueError as e:
            raise QuarkError("夸克返回了非 JSON 内容") from e

        if not isinstance(payload, dict):
            raise QuarkError("夸克返回格式异常")
        status = payload.get("status")
        code = payload.get("code")
        if allow_any:
            return payload
        success_flag = payload.get("success")
        code_ok = code in (None, 0, "0", "OK", "ok")
        status_ok = status in (None, 200, "200")
        if success_flag is False or not status_ok or (not code_ok and success_flag is not True):
            message = payload.get("message") or payload.get("msg") or "夸克请求失败"
            try:
                sys.stderr.write("quark api error path=%s code=%r status=%r payload=%s\n"
                                 % (path, code, status,
                                    json.dumps(payload, ensure_ascii=False)[:800]))
            except Exception:
                pass
            raise self._map_error(message, code, status)
        return payload

    @staticmethod
    def _map_error(message: str, code=None, status=None) -> QuarkError:
        msg = str(message or "")
        low = msg.lower()
        if "ciphertext" in low or "cipher" in low:
            return QuarkAuthError(
                "Cookie 不完整或 __puus 已失效，请重新登录（建议用扫码登录）",
                code, status,
            )
        if status in (401, 403) or code in (401, 403) or any(
            k in msg for k in ("登录", "未登录", "账号", "cookie", "凭证")
        ):
            return QuarkAuthError(msg or "登录失效", code, status)
        if "空间" in msg or "容量" in msg:
            return QuarkSpaceError(msg or "网盘空间不足", code, status)
        if any(k in low for k in ("share")) or any(
            k in msg for k in ("分享", "失效", "不存在", "提取码", "过期", "取消")
        ):
            return QuarkShareError(msg or "分享不可用", code, status)
        return QuarkError(msg or "夸克请求失败", code, status)

    def _p(self, **kw) -> dict:
        out = {"pr": "ucpro", "fr": "pc", "uc_param_str": ""}
        out.update(kw)
        return out

    # ── 账号 ────────────────────────────────────────────────

    def account_info(self) -> dict:
        if "__uid" not in self.cookie:
            raise QuarkAuthError("Cookie 里缺少 __uid，请从已登录的 pan.quark.cn 复制完整 Cookie")
        params = {"fr": "pc", "platform": "pc"}
        payload = self._request("GET", self.account_url, params=params)
        data = payload.get("data")
        if not data:
            raise QuarkAuthError("Cookie 无效或已过期")
        return data

    # ── 扫码登录 ────────────────────────────────────────────

    def qr_payload(self, token: str) -> str:
        qs = urllib.parse.urlencode({
            "token": token,
            "client_id": "532",
            "ssb": "weblogin",
            "uc_param_str": "",
            "uc_biz_str": "S:custom|OPT:SAREA@0|OPT:IMMERSIVE@1|OPT:BACK_BTN_STYLE@0",
        })
        return QR_PAYLOAD + "?" + qs

    def qr_start(self) -> dict:
        payload = self._request(
            "GET", QR_TOKEN_URL,
            params={"client_id": "532", "v": "1.2", "request_id": uuid.uuid4().hex},
            allow_any=True,
        )
        if payload.get("status") != 2000000:
            raise QuarkError(payload.get("message") or "获取扫码 token 失败")
        token = ((payload.get("data") or {}).get("members") or {}).get("token") or ""
        if not token:
            raise QuarkError("获取扫码 token 失败")
        return {"token": token, "payload": self.qr_payload(token)}

    def qr_poll(self, token: str) -> dict:
        if not token:
            raise QuarkError("缺少扫码 token")
        payload = self._request(
            "GET", QR_POLL_URL,
            params={"client_id": "532", "v": "1.2", "token": token,
                    "request_id": uuid.uuid4().hex},
            allow_any=True,
        )
        status = payload.get("status")
        if status == 2000000:
            ticket = ((payload.get("data") or {}).get("members") or {}).get("service_ticket") or ""
            if not ticket:
                raise QuarkError("扫码成功但没有拿到 service_ticket")
            result = self.qr_exchange(ticket)
            result["status"] = "confirmed"
            return result
        if status == 50004001:
            return {"status": "waiting"}
        if status == 50004002:
            return {"status": "expired"}
        raise QuarkError(payload.get("message") or "扫码状态查询失败")

    def qr_exchange(self, ticket: str) -> dict:
        """service_ticket → pan Cookie：同一会话按顺序 GET 5 个接口。"""
        jar = CookieJar()
        opener = build_opener(HTTPCookieProcessor(jar))
        headers = {
            "user-agent": UA,
            "accept": "application/json, text/plain, */*",
            "origin": "https://pan.quark.cn",
            "referer": "https://pan.quark.cn/",
            "accept-encoding": "identity",
        }

        def get(url: str, params: dict | None = None):
            if params:
                url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
            req = Request(url, headers=headers)
            try:
                with opener.open(req, timeout=self.timeout) as resp:
                    resp.read(1024 * 1024)
            except HTTPError as e:
                try:
                    e.read(64 * 1024)
                except Exception:
                    pass
            except (URLError, TimeoutError, OSError) as e:
                raise QuarkError("扫码登录网络失败：%s" % e) from e

        get("https://uop.quark.cn/")
        get("https://pan.quark.cn/")
        get("https://pan.quark.cn/account/info", {"st": ticket, "lw": "scan"})
        get("https://pan.quark.cn/account/user_login_method_info",
            {"fr": "pc", "platform": "pc"})
        get("https://drive-pc.quark.cn/1/clouddrive/auth/pc/flush",
            {"pr": "ucpro", "fr": "pc", "uc_param_str": ""})

        pairs = {}
        for c in jar:
            if c.name and c.value:
                pairs[c.name] = c.value
        cookie = "; ".join("%s=%s" % (k, v) for k, v in pairs.items())
        if "__pus" not in pairs or "__puus" not in pairs or "__uid" not in pairs:
            raise QuarkAuthError("扫码成功，但换取夸克 Cookie 失败，请重试或改用 Cookie 登录")
        try:
            info = QuarkClient(cookie).account_info()
        except QuarkError:
            time.sleep(0.8)
            info = QuarkClient(cookie).account_info()
        return {
            "cookie": cookie,
            "nickname": info.get("nickname") or "",
            "member_type": info.get("member_type") or "",
        }

    # ── 分享 ────────────────────────────────────────────────

    @staticmethod
    def parse_share_url(url: str) -> tuple[str, str]:
        m = re.search(r"/s/([A-Za-z0-9]+)", url or "")
        if not m:
            raise QuarkShareError("不是有效的夸克分享链接")
        pwd_id = m.group(1)
        p = re.search(r"[?&](?:pwd|password)=([A-Za-z0-9]+)", url or "")
        return pwd_id, (p.group(1) if p else "")

    def get_stoken(self, pwd_id: str, passcode: str = "") -> str:
        payload = self._request(
            "POST",
            "/1/clouddrive/share/sharepage/token",
            params=self._p(),
            body={"pwd_id": pwd_id, "passcode": passcode},
        )
        data = payload.get("data") or {}
        stoken = data.get("stoken")
        if not stoken:
            raise QuarkShareError(payload.get("message") or "分享需要提取码或已失效")
        return stoken

    def share_detail(self, pwd_id: str, stoken: str, pdir_fid: str = "0") -> list[dict]:
        out = []
        page = 1
        while True:
            params = self._p(
                pwd_id=pwd_id, stoken=stoken, pdir_fid=pdir_fid or "0",
                force="0", _page=page, _size="50", _fetch_banner="0",
                _fetch_share="0", _fetch_total="1",
                _sort="file_type:asc,updated_at:desc", ver="2",
                fetch_share_full_path="0",
            )
            payload = self._request(
                "GET", "/1/clouddrive/share/sharepage/detail", params=params
            )
            data = payload.get("data") or {}
            rows = data.get("list") or []
            if not rows:
                break
            out.extend(rows)
            total = (payload.get("metadata") or {}).get("_total")
            if total is not None and len(out) >= int(total):
                break
            page += 1
            if page > 40:
                break
        return out

    # ── 目录 ────────────────────────────────────────────────

    def get_fids(self, paths: list[str]) -> list[dict]:
        out = []
        todo = list(paths)
        while todo:
            batch, todo = todo[:50], todo[50:]
            payload = self._request(
                "POST", "/1/clouddrive/file/info/path_list",
                params=self._p(),
                body={"file_path": batch, "namespace": "0"},
            )
            out.extend(payload.get("data") or [])
        return out

    def mkdir(self, path: str) -> dict:
        payload = self._request(
            "POST", "/1/clouddrive/file", params=self._p(),
            body={"pdir_fid": "0", "file_name": "", "dir_path": path,
                  "dir_init_lock": False},
        )
        return payload.get("data") or {}

    def ensure_dir(self, path: str) -> str:
        path = "/" + "/".join([p for p in (path or "/").split("/") if p])
        if path == "/":
            return "0"
        found = self.get_fids([path])
        for row in found:
            if row.get("file_path") == path and row.get("fid"):
                return row["fid"]
        data = self.mkdir(path)
        if data.get("fid"):
            return data["fid"]
        # 并发/已存在时再查一次
        found = self.get_fids([path])
        for row in found:
            if row.get("file_path") == path and row.get("fid"):
                return row["fid"]
        raise QuarkError("创建目录失败：%s" % path)

    def ls_dir(self, pdir_fid: str = "0", dirs_only: bool = False) -> list[dict]:
        out = []
        page = 1
        while True:
            params = self._p(
                pdir_fid=pdir_fid or "0", _page=page, _size="50",
                _fetch_total="1", _fetch_sub_dirs="0",
                _sort="file_type:asc,updated_at:desc",
                _fetch_full_path="0", fetch_all_file=1,
                fetch_risk_file_name=1,
            )
            payload = self._request(
                "GET", "/1/clouddrive/file/sort", params=params
            )
            data = payload.get("data") or {}
            rows = data.get("list") or []
            if not rows:
                break
            out.extend(rows)
            total = (payload.get("metadata") or {}).get("_total")
            if total is not None and len(out) >= int(total):
                break
            page += 1
            if page > 40:
                break
        if dirs_only:
            out = [x for x in out if x.get("dir")]
        return out

    def list_dirs(self, pdir_fid: str = "0") -> list[dict]:
        return [
            {"fid": x.get("fid", ""), "name": x.get("file_name", ""),
             "updated": x.get("updated_at", 0)}
            for x in self.ls_dir(pdir_fid, dirs_only=True)
            if x.get("fid") and x.get("file_name")
        ]

    # ── 转存 ────────────────────────────────────────────────

    def save_files(self, items: list[dict], to_pdir_fid: str,
                   pwd_id: str, stoken: str) -> str:
        body = {
            "fid_list": [x["fid"] for x in items],
            "fid_token_list": [x.get("share_fid_token", "") for x in items],
            "to_pdir_fid": to_pdir_fid,
            "pwd_id": pwd_id,
            "stoken": stoken,
            "pdir_fid": "0",
            "scene": "link",
        }
        params = self._p(
            app="clouddrive",
            __dt=int(random.uniform(1, 5) * 60 * 1000),
            __t=datetime.now().timestamp(),
        )
        payload = self._request(
            "POST", "/1/clouddrive/share/sharepage/save",
            params=params, body=body,
        )
        data = payload.get("data") or {}
        task_id = data.get("task_id")
        if not task_id:
            raise QuarkError(payload.get("message") or "转存任务创建失败")
        return task_id

    def query_task(self, task_id: str, timeout: float = 180) -> dict:
        start = time.time()
        retry = 0
        while True:
            params = self._p(
                task_id=task_id, retry_index=retry,
                __dt=int(random.uniform(1, 5) * 60 * 1000),
                __t=datetime.now().timestamp(),
            )
            payload = self._request(
                "GET", "/1/clouddrive/task", params=params
            )
            data = payload.get("data") or {}
            status = data.get("status")
            if status == 2:
                return data
            if status in (3, 4, 5):
                raise QuarkError(data.get("message") or "转存任务失败")
            if time.time() - start > timeout:
                raise QuarkError("转存任务超时，可稍后在夸克网盘里查看")
            retry += 1
            time.sleep(0.6)

    def verify_names(self, pdir_fid: str, names: list[str],
                     timeout: float = 12) -> bool:
        want = set(names)
        start = time.time()
        while True:
            have = {x.get("file_name", "") for x in self.ls_dir(pdir_fid)}
            if want <= have or not want:
                return True
            if time.time() - start > timeout:
                return False
            time.sleep(0.8)

    def save_share(self, share_url: str, save_path: str, progress=None) -> dict:
        """完整转存：解析分享 → 建目录 → 去重 → 提交 → 等任务 → 回读。"""
        cb = progress or (lambda p, m: None)
        pwd_id, passcode = self.parse_share_url(share_url)

        cb(8, "读取分享信息")
        stoken = self.get_stoken(pwd_id, passcode)

        cb(18, "列出分享文件")
        items = self.share_detail(pwd_id, stoken)
        if not items:
            raise QuarkShareError("分享为空，或文件已被分享者删除")
        names = [x.get("file_name", "") for x in items]
        if not any(names):
            raise QuarkShareError("分享里没有可转存的文件")

        cb(32, "准备目标目录")
        target_fid = self.ensure_dir(save_path)
        existing = {x.get("file_name", "") for x in self.ls_dir(target_fid)}
        todo = [x for x in items if x.get("file_name") not in existing]
        skipped = [x.get("file_name", "") for x in items if x.get("file_name") in existing]
        if not todo:
            cb(100, "已存在，无需重复转存")
            return {
                "saved": [], "skipped": [n for n in skipped if n],
                "task_id": "", "verified": True, "target_fid": target_fid,
            }

        cb(45, "提交转存任务")
        task_id = self.save_files(todo, target_fid, pwd_id, stoken)

        cb(65, "等待夸克处理")
        self.query_task(task_id)

        cb(90, "回读目标目录")
        want = [x.get("file_name", "") for x in todo if x.get("file_name")]
        verified = self.verify_names(target_fid, want)
        cb(100, "完成" if verified else "已提交，回读暂未看到文件")
        return {
            "saved": want,
            "skipped": [n for n in skipped if n],
            "task_id": task_id,
            "verified": verified,
            "target_fid": target_fid,
        }
