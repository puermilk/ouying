"""偶影 · 本地 HTTP 服务（纯 Python 标准库）。

路由：
  GET  /api/health
  GET  /api/home
  GET  /api/browse?cat=short&page=1&genre=&year=&letter=&sort=
  GET  /api/search?q=
  GET  /api/title/<id>
  GET  /api/img?u=<url>
  GET  /api/settings
  POST /api/settings
  GET  /...                 静态 UI
"""

from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import os
import re
import secrets
import signal
import socket
import socketserver
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, HTTPServer, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, unquote, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import source as wogg  # noqa: E402
from quark import QuarkAuthError, QuarkClient, QuarkError, QuarkShareError  # noqa: E402
from store import Cache  # noqa: E402
from tasks import TaskStore, TaskWorker  # noqa: E402

VERSION = "1.0.10"
APP_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(APP_DIR, "static")

DEFAULT_SETTINGS = {
    "savePath": "/影视/网盘转存",
    "port": 22669,
    "csrf": "",
    "quark": {"cookie": "", "nickname": "", "updated": 0},
}

# 源站地址内置，不在应用里单独设置；分类页统一带 /vodtype/{id}.html
SOURCE_MIRRORS = ["https://woggpan.888484.xyz", "https://www.wogg.net"]

# 飞牛统一网关前缀：手机 App 从外网打开时走 https://<fnID>.fnos.net/app/ouying
GATEWAY_PREFIX = "/app/ouying"

TTL = {"home": 300, "browse": 600, "search": 120, "detail": 1800}
IMG_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
    "image/avif": ".avif",
    "image/svg+xml": ".svg",
}


def _relative_api(value):
    """把 /api/... 改成相对路径，使页面在 /app/ouying/ 网关前缀下也能取到数据。"""
    if isinstance(value, str):
        return value[1:] if value.startswith("/api/") else value
    if isinstance(value, list):
        return [_relative_api(v) for v in value]
    if isinstance(value, dict):
        return {k: _relative_api(v) for k, v in value.items()}
    return value


def _blend(defaults: dict, user: dict) -> dict:
    out = json.loads(json.dumps(defaults))
    for k, v in (user or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k].update(v)
        else:
            out[k] = v
    return out


class App:
    def __init__(self, data_dir: str, static_dir: str = STATIC_DIR,
                 start_worker: bool = True):
        self.data_dir = data_dir
        self.static_dir = static_dir
        self.img_dir = os.path.join(data_dir, "img")
        os.makedirs(self.img_dir, exist_ok=True)
        self.settings_path = os.path.join(data_dir, "settings.json")
        self.settings = self._load_settings()
        if "mirrors" in self.settings:
            self.settings.pop("mirrors", None)
            self._write_settings()
        if not self.settings.get("csrf"):
            self.settings["csrf"] = secrets.token_hex(16)
            self._write_settings()
        self.csrf = self.settings["csrf"]
        self.source = wogg.WoggSource(SOURCE_MIRRORS)
        self.cache = Cache(os.path.join(data_dir, "cache.db"))
        self.tasks = TaskStore(os.path.join(data_dir, "tasks.db"))
        self.tasks.recover()
        self.worker = TaskWorker(self.tasks, self.quark_cookie, runner=self._run_quark)
        if start_worker:
            self.worker.start()

    # —— 设置 ——

    def _load_settings(self) -> dict:
        try:
            with open(self.settings_path, "r", encoding="utf-8") as f:
                return _blend(DEFAULT_SETTINGS, json.load(f))
        except (OSError, ValueError):
            return json.loads(json.dumps(DEFAULT_SETTINGS))

    def _write_settings(self) -> None:
        with open(self.settings_path, "w", encoding="utf-8") as f:
            json.dump(self.settings, f, ensure_ascii=False, indent=2)
        try:
            os.chmod(self.settings_path, 0o600)
        except OSError:
            pass

    def save_settings(self, patch: dict) -> dict:
        patch = {k: v for k, v in (patch or {}).items() if k in ("savePath",)}
        if "savePath" in patch:
            p = str(patch["savePath"]).strip()
            if not p.startswith("/") or ".." in p:
                raise ValueError("savePath 必须是以 / 开头的绝对路径")
            patch["savePath"] = p
        self.settings = _blend(self.settings, patch)
        self._write_settings()
        return self.settings

    def public_settings(self) -> dict:
        out = json.loads(json.dumps(self.settings))
        out.pop("mirrors", None)
        q = out.get("quark") or {}
        q["cookie"] = ""
        q["cookie_set"] = bool((self.settings.get("quark") or {}).get("cookie"))
        out["quark"] = q
        return out

    # —— 夸克 ——

    def quark_cookie(self) -> str:
        return str((self.settings.get("quark") or {}).get("cookie") or "").strip()

    def quark_status(self) -> dict:
        q = self.settings.get("quark") or {}
        return {
            "logged_in": bool((q.get("cookie") or "").strip()),
            "nickname": q.get("nickname") or "",
            "updated": q.get("updated") or 0,
            "cookie_set": bool((q.get("cookie") or "").strip()),
            "savePath": self.settings.get("savePath", DEFAULT_SETTINGS["savePath"]),
        }

    def quark_client(self, cookie: str) -> QuarkClient:
        kw = {}
        drive = os.environ.get("OUYING_QUARK_DRIVE")
        account = os.environ.get("OUYING_QUARK_ACCOUNT")
        if drive:
            kw["drive_base"] = drive
        if account:
            kw["account_url"] = account
        return QuarkClient(cookie, **kw)

    def _run_quark(self, task: dict, cookie: str, progress) -> dict:
        return self.quark_client(cookie).save_share(
            task["share_url"], task["save_path"], progress
        )

    def quark_login(self, cookie: str) -> dict:
        cookie = (cookie or "").strip()
        if not cookie:
            raise ValueError("Cookie 不能为空")
        try:
            info = self.quark_client(cookie).account_info()
        except QuarkError as e:
            detail = e.message if not e.code else "%s（code=%s）" % (e.message, e.code)
            raise ValueError(detail) from e
        self.settings["quark"] = {
            "cookie": cookie,
            "nickname": info.get("nickname") or "",
            "updated": time.time(),
        }
        self._write_settings()
        return self.quark_status()

    def quark_logout(self) -> dict:
        self.settings["quark"] = {"cookie": "", "nickname": "", "updated": 0}
        self._write_settings()
        return self.quark_status()

    def quark_check(self) -> dict:
        cookie = self.quark_cookie()
        if not cookie:
            raise QuarkAuthError("未登录夸克")
        info = self.quark_client(cookie).account_info()
        self.settings["quark"]["nickname"] = info.get("nickname") or ""
        self.settings["quark"]["updated"] = time.time()
        self._write_settings()
        return self.quark_status()

    def quark_dirs(self, fid: str = "0") -> list[dict]:
        cookie = self.quark_cookie()
        if not cookie:
            raise QuarkAuthError("未登录夸克")
        return self.quark_client(cookie).list_dirs(fid or "0")

    def quark_qr_start(self) -> dict:
        return self.quark_client("").qr_start()

    def quark_qr_poll(self, token: str) -> dict:
        result = self.quark_client("").qr_poll(token)
        if result.get("status") != "confirmed":
            return {"status": result.get("status") or "waiting"}
        self.settings["quark"] = {
            "cookie": result.get("cookie") or "",
            "nickname": result.get("nickname") or "",
            "updated": time.time(),
        }
        self._write_settings()
        return {"status": "confirmed", "quark": self.quark_status()}

    # —— 任务 ——

    def create_task(self, payload: dict) -> tuple[dict, bool]:
        if not self.quark_cookie():
            raise QuarkAuthError("未登录夸克，请先在设置里保存 Cookie")
        share_url = str(payload.get("share_url") or "").strip()
        if not share_url.startswith("http") or "pan.quark.cn" not in share_url:
            raise ValueError("只支持 pan.quark.cn 的分享链接")
        QuarkClient.parse_share_url(share_url)
        save_path = str(payload.get("save_path") or self.settings.get("savePath") or "/").strip()
        if not save_path.startswith("/") or ".." in save_path:
            raise ValueError("保存目录必须以 / 开头")
        title = str(payload.get("title") or "").strip()[:120]
        poster = str(payload.get("poster") or "").strip()[:500]
        return self.tasks.add(share_url, title, poster, save_path)

    def retry_task(self, task_id: str) -> dict | None:
        return self.tasks.retry(task_id)

    def cancel_task(self, task_id: str) -> dict | None:
        return self.tasks.cancel(task_id)

    def delete_task(self, task_id: str) -> bool:
        return self.tasks.delete(task_id)

    def clear_tasks(self) -> int:
        return self.tasks.clear_finished()

    # —— 缓存 ——

    def cached(self, key: str, ttl: float, fn):
        hit = self.cache.get(key)
        if hit is not None:
            return hit
        value = fn()
        self.cache.set(key, value, ttl)
        return value

    # —— URL 代理 ——

    def _resolve_image_url(self, url: str) -> str:
        if not url:
            return ""
        if url.startswith("/db.php?url="):
            embedded = parse_qs(urlparse(url).query).get("url", [""])[0]
            if embedded.startswith("http"):
                return embedded
        if url.startswith("//"):
            return "https:" + url
        if url.startswith("/"):
            base = (self.source.active or SOURCE_MIRRORS[0]).rstrip("/")
            return base + url
        return url

    def _proxy_url(self, url: str) -> str:
        url = self._resolve_image_url(url)
        if not url:
            return ""
        if url.startswith("/api/img"):
            return url
        return "/api/img?u=" + quote(url, safe="")

    def proxy_item(self, item: dict) -> dict:
        out = dict(item)
        origin = out.get("poster") or ""
        if origin:
            out["posterOrigin"] = self._resolve_image_url(origin)
            out["poster"] = self._proxy_url(origin)
        if out.get("backdrop"):
            out["backdropOrigin"] = self._resolve_image_url(out["backdrop"])
            out["backdrop"] = self._proxy_url(out["backdrop"])
        return out

    def _cat_id(self, item: dict, section_title: str = "") -> str:
        for c in wogg.CATEGORIES:
            if section_title and section_title == c["name"]:
                return c["id"]
        cat = (item.get("cat") or "").strip()
        for c in wogg.CATEGORIES:
            if cat in (c["short"], c["name"]):
                return c["id"]
        return ""

    # —— API 数据 ——

    def home(self) -> dict:
        data = self.cached("home", TTL["home"], self.source.home)
        out = {"banners": [], "sections": [], "featured": None}
        for b in data.get("banners", []):
            b = self.proxy_item(b)
            b["catId"] = self._cat_id(b, b.get("cat", ""))
            out["banners"].append(b)
        for sec in data.get("sections", []):
            items = []
            for item in sec.get("items", []):
                item = dict(item)
                item["catId"] = self._cat_id(item, sec.get("title", ""))
                items.append(self.proxy_item(item))
            out["sections"].append({"title": sec.get("title", ""), "items": items})
        feat = data.get("featured")
        if feat:
            feat = dict(feat)
            feat["catId"] = self._cat_id(feat, feat.get("cat", ""))
            out["featured"] = self.proxy_item(feat)
        return out

    def browse(self, cat: str, page: int, filters: dict) -> dict:
        key = "browse:%s:%s:%s" % (
            cat, page, json.dumps(filters, sort_keys=True, ensure_ascii=False)
        )
        data = self.cached(key, TTL["browse"], lambda: self.source.browse(cat, page, filters))
        out = dict(data)
        out["items"] = []
        for item in data.get("items", []):
            item = dict(item)
            item["catId"] = cat
            out["items"].append(self.proxy_item(item))
        return out

    def search(self, q: str) -> dict:
        data = self.cached("search:" + q, TTL["search"], lambda: self.source.search(q))
        out = {"query": data.get("query", q), "items": []}
        for item in data.get("items", []):
            item = dict(item)
            item["catId"] = self._cat_id(item)
            out["items"].append(self.proxy_item(item))
        return out

    def detail(self, vid: str) -> dict:
        data = self.cached("detail:" + vid, TTL["detail"], lambda: self.source.detail(vid))
        out = self.proxy_item(data)
        if not out.get("catId"):
            out["catId"] = self._cat_id(out)
        out["related"] = [self.proxy_item(x) for x in data.get("related", [])]
        out["sources"] = data.get("sources", [])
        return out

    # —— 图片 ——

    def image(self, url: str) -> tuple[bytes, str]:
        host = (urlparse(url).hostname or "").lower()
        mirror_hosts = {(urlparse(m).hostname or "").lower() for m in SOURCE_MIRRORS}
        if not (wogg.image_allowed(url) or host in mirror_hosts):
            raise wogg.SourceError("图片域名不在白名单")
        key = hashlib.sha1(url.encode("utf-8")).hexdigest()
        for ext in (".webp", ".jpg", ".png", ".gif", ".avif", ".svg"):
            path = os.path.join(self.img_dir, key + ext)
            if os.path.isfile(path):
                with open(path, "rb") as f:
                    return f.read(), _ctype_for(ext)
        # 允许并发下载；用唯一临时名 + 原子替换，避免多线程互相覆盖
        raw, ctype = wogg.fetch_bytes(url)
        ext = IMG_TYPES.get(ctype, ".img")
        path = os.path.join(self.img_dir, key + ext)
        tmp = path + ".%d.%d.tmp" % (os.getpid(), threading.get_ident())
        with open(tmp, "wb") as f:
            f.write(raw)
        os.replace(tmp, path)
        return raw, ctype

    def clear_cache(self) -> int:
        freed = self.cache.size()
        self.cache.clear()
        try:
            for name in os.listdir(self.img_dir):
                path = os.path.join(self.img_dir, name)
                if os.path.isfile(path):
                    os.remove(path)
        except OSError:
            pass
        return freed

    def close(self):
        if self.worker.is_alive():
            self.worker.stop()
            self.worker.join(timeout=3)
        self.tasks.close()
        self.cache.close()


def _ctype_for(ext: str) -> str:
    return {
        ".webp": "image/webp", ".jpg": "image/jpeg", ".png": "image/png",
        ".gif": "image/gif", ".avif": "image/avif", ".svg": "image/svg+xml",
    }.get(ext, "application/octet-stream")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "ouying/" + VERSION
    app: App = None  # type: ignore

    def address_string(self):
        try:
            return self.client_address[0] or "unix"
        except (TypeError, IndexError):
            return "unix"

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))

    def _routed(self):
        """去掉统一网关前缀。返回 (path, query)；需要跳转时返回 (None, None)。"""
        parsed = urlparse(self.path)
        path = parsed.path
        if path == GATEWAY_PREFIX:
            query = ("?" + parsed.query) if parsed.query else ""
            self._redirect(GATEWAY_PREFIX + "/" + query)
            return None, None
        if path.startswith(GATEWAY_PREFIX + "/"):
            path = path[len(GATEWAY_PREFIX):]
        return path, parse_qs(parsed.query, keep_blank_values=True)

    def do_GET(self):
        try:
            path, query = self._routed()
            if path is None:
                return
            if path.startswith("/api/"):
                self._api_get(path, query)
            else:
                self._static(path)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:
            traceback.print_exc()
            self._json(500, {"ok": False, "error": "内部错误"})

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        if length > 128 * 1024:
            raise ValueError("请求体过大")
        body = self.rfile.read(length) if length else b"{}"
        data = json.loads(body.decode("utf-8") or "{}")
        if not isinstance(data, dict):
            raise ValueError("请求体必须是对象")
        return data

    def _csrf_ok(self) -> bool:
        token = (self.headers.get("X-CSRF-Token") or "").strip()
        if token and token == self.app.csrf:
            return True
        cookie = self.headers.get("Cookie") or ""
        m = re.search(r"(?:^|;\s*)ouying_csrf=([^;]+)", cookie)
        return bool(m and m.group(1) == self.app.csrf)

    def do_POST(self):
        path, _ = self._routed()
        if path is None:
            return
        if not path.startswith("/api/"):
            self._json(404, {"ok": False, "error": "not found"})
            return
        if not self._csrf_ok():
            self._json(403, {"ok": False, "error": "CSRF 校验失败，请刷新页面"})
            return
        try:
            body = self._read_json()
            if path == "/api/cache/clear":
                self._json(200, {"ok": True, "freed": self.app.clear_cache()})
                return
            if path == "/api/settings":
                patch = {k: body[k] for k in ("savePath",) if k in body}
                self.app.save_settings(patch)
                self._json(200, {"ok": True, "settings": self.app.public_settings()})
                return
            if path == "/api/quark/login":
                status = self.app.quark_login(str(body.get("cookie") or ""))
                self._json(200, {"ok": True, "quark": status})
                return
            if path == "/api/quark/logout":
                self._json(200, {"ok": True, "quark": self.app.quark_logout()})
                return
            if path == "/api/quark/check":
                self._json(200, {"ok": True, "quark": self.app.quark_check()})
                return
            if path == "/api/quark/qr/start":
                self._json(200, {"ok": True, **self.app.quark_qr_start()})
                return
            if path == "/api/quark/qr/poll":
                self._json(200, {"ok": True, **self.app.quark_qr_poll(str(body.get("token") or ""))})
                return
            if path == "/api/tasks":
                task, created = self.app.create_task(body)
                self._json(200, {"ok": True, "task": task, "created": created})
                return
            if path == "/api/tasks/clear":
                self._json(200, {"ok": True, "deleted": self.app.clear_tasks()})
                return
            if path.startswith("/api/tasks/") and path.endswith("/retry"):
                task_id = path.split("/")[3]
                task = self.app.retry_task(task_id)
                if not task:
                    self._json(404, {"ok": False, "error": "任务不存在或不是失败状态"})
                else:
                    self._json(200, {"ok": True, "task": task})
                return
            if path.startswith("/api/tasks/") and path.endswith("/cancel"):
                task_id = path.split("/")[3]
                task = self.app.cancel_task(task_id)
                if not task:
                    self._json(404, {"ok": False, "error": "任务不存在或不是排队状态"})
                else:
                    self._json(200, {"ok": True, "task": task})
                return
            if path.startswith("/api/tasks/") and path.endswith("/delete"):
                task_id = path.split("/")[3]
                if self.app.delete_task(task_id):
                    self._json(200, {"ok": True})
                else:
                    self._json(404, {"ok": False, "error": "任务不存在或仍在进行中"})
                return
            self._json(404, {"ok": False, "error": "not found"})
        except QuarkAuthError as e:
            sys.stderr.write("quark auth error: %s\n" % e.message)
            self._json(401, {"ok": False, "error": e.message})
        except QuarkShareError as e:
            sys.stderr.write("quark share error: %s\n" % e.message)
            self._json(400, {"ok": False, "error": e.message})
        except QuarkError as e:
            sys.stderr.write("quark error: %s\n" % e.message)
            self._json(502, {"ok": False, "error": e.message})
        except (ValueError, json.JSONDecodeError) as e:
            sys.stderr.write("api %s error: %s\n" % (path, e))
            self._json(400, {"ok": False, "error": str(e)})
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception:
            traceback.print_exc()
            self._json(500, {"ok": False, "error": "内部错误"})

    # —— API ——

    def _api_get(self, path: str, qs: dict):
        if path == "/api/health":
            self._json(200, {
                "ok": True, "version": VERSION,
                "active": self.app.source.active,
                "cache_bytes": self.app.cache.size(),
                "tasks": self.app.tasks.stats(),
                "quark": self.app.quark_status()["logged_in"],
            })
            return

        if path == "/api/home":
            data = self.app.home()
            data.update({
                "categories": wogg.CATEGORIES,
                "quark": self.app.quark_status(),
                "savePath": self.app.settings.get("savePath", DEFAULT_SETTINGS["savePath"]),
                "source": {"base": "https://www.wogg.net", "editable": False},
            })
            self._json(200, {"ok": True, **data})
            return

        if path == "/api/browse":
            cat = (qs.get("cat") or ["short"])[0]
            if cat not in wogg.CAT_BY_ID:
                self._json(400, {"ok": False, "error": "未知分类"})
                return
            try:
                page = max(1, min(1000, int((qs.get("page") or ["1"])[0])))
            except ValueError:
                page = 1
            filters = {}
            for k in ("genre", "year", "letter", "sort"):
                v = (qs.get(k) or [""])[0].strip()
                if v and v != "全部":
                    filters[k] = v
            self._json(200, {"ok": True, **self.app.browse(cat, page, filters)})
            return

        if path == "/api/search":
            q = (qs.get("q") or [""])[0].strip()[:60]
            self._json(200, {"ok": True, **self.app.search(q)})
            return

        if path.startswith("/api/title/"):
            vid = path.rsplit("/", 1)[-1]
            self._json(200, {"ok": True, "item": self.app.detail(vid)})
            return

        if path == "/api/tasks":
            status = (qs.get("status") or [""])[0]
            limit = (qs.get("limit") or ["100"])[0]
            try:
                limit = int(limit)
            except ValueError:
                limit = 100
            self._json(200, {
                "ok": True,
                "tasks": self.app.tasks.list(status or None, limit),
                "stats": self.app.tasks.stats(),
            })
            return

        if path.startswith("/api/tasks/"):
            task = self.app.tasks.get(path.rsplit("/", 1)[-1])
            if not task:
                self._json(404, {"ok": False, "error": "任务不存在"})
            else:
                self._json(200, {"ok": True, "task": task})
            return

        if path == "/api/quark":
            self._json(200, {"ok": True, "quark": self.app.quark_status()})
            return

        if path == "/api/quark/dirs":
            fid = (qs.get("fid") or ["0"])[0] or "0"
            try:
                dirs = self.app.quark_dirs(fid)
            except QuarkAuthError as e:
                self._json(401, {"ok": False, "error": e.message})
                return
            except QuarkError as e:
                self._json(502, {"ok": False, "error": e.message})
                return
            self._json(200, {"ok": True, "fid": fid, "dirs": dirs})
            return

        if path == "/api/img":
            url = unquote((qs.get("u") or [""])[0])
            try:
                raw, ctype = self.app.image(url)
            except wogg.SourceError as e:
                self._json(404, {"ok": False, "error": str(e)})
                return
            self._bytes(200, raw, ctype, "public, max-age=604800, immutable")
            return

        if path == "/api/settings":
            self._json(200, {
                "ok": True,
                "settings": self.app.public_settings(),
                "cache_bytes": self.app.cache.size(),
            })
            return

        self._json(404, {"ok": False, "error": "not found"})

    # —— 静态文件 ——

    def _static(self, path: str):
        if path in ("", "/"):
            path = "/index.html"
        root = os.path.realpath(self.app.static_dir)
        full = os.path.realpath(os.path.join(root, path.lstrip("/")))
        if not (full == root or full.startswith(root + os.sep)):
            self._json(403, {"ok": False, "error": "forbidden"})
            return
        if not os.path.isfile(full):
            if "." not in os.path.basename(path):
                full = os.path.join(root, "index.html")
            if not os.path.isfile(full):
                self._json(404, {"ok": False, "error": "not found"})
                return
        ctype = mimetypes.guess_type(full)[0] or "application/octet-stream"
        if ctype == "text/javascript":
            ctype = "text/javascript; charset=utf-8"
        elif ctype.startswith("text/") or ctype in ("application/json",):
            ctype += "; charset=utf-8"
        with open(full, "rb") as f:
            body = f.read()
        if ctype.startswith("text/html") or ctype.startswith("text/css") or ctype.startswith("text/javascript") or ctype.startswith("application/javascript"):
            cache = "no-store"
        else:
            cache = "public, max-age=3600"
        extra = None
        if ctype.startswith("text/html"):
            extra = {"Set-Cookie": "ouying_csrf=%s; Path=/; SameSite=Lax" % self.app.csrf}
        self._bytes(200, body, ctype, cache, extra)

    # —— 响应 ——

    def _json(self, status: int, data: dict):
        body = json.dumps(_relative_api(data), ensure_ascii=False,
                          separators=(",", ":")).encode("utf-8")
        self._bytes(status, body, "application/json; charset=utf-8", "no-store")

    def _redirect(self, location: str):
        self.send_response(301)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    def _bytes(self, status: int, body: bytes, ctype: str, cache: str, extra=None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)


class UnixHTTPServer(socketserver.ThreadingMixIn, HTTPServer):
    """监听 Unix Socket，供飞牛统一网关（/app/ouying）转发。"""

    address_family = socket.AF_UNIX
    daemon_threads = True

    def server_bind(self):
        socketserver.TCPServer.server_bind(self)
        self.server_name = "unix"
        self.server_port = 0


def main():
    parser = argparse.ArgumentParser(description="偶影 · 本地服务")
    parser.add_argument("--host", default=os.environ.get("OUYING_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("OUYING_PORT", "22669")))
    parser.add_argument("--data", default=os.environ.get("OUYING_DATA", os.path.join(APP_DIR, "data")))
    args = parser.parse_args()

    os.makedirs(args.data, exist_ok=True)
    app = App(args.data)
    Handler.app = app

    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    httpd.daemon_threads = True
    servers = [httpd]

    socket_path = (os.environ.get("OUYING_SOCKET") or "").strip()
    if socket_path:
        try:
            parent = os.path.dirname(socket_path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            if os.path.exists(socket_path):
                os.unlink(socket_path)
            unixd = UnixHTTPServer(socket_path, Handler)
            unixd.daemon_threads = True
            try:
                os.chmod(socket_path, 0o666)
            except OSError:
                pass
            servers.append(unixd)
        except OSError as e:
            socket_path = ""
            print("统一网关 Socket 创建失败：%s" % e, file=sys.stderr, flush=True)

    stop = threading.Event()

    def _shutdown(signum, frame):
        stop.set()

    signal.signal(signal.SIGTERM, _shutdown)
    signal.signal(signal.SIGINT, _shutdown)

    threads = [
        threading.Thread(target=s.serve_forever, kwargs={"poll_interval": 0.4}, daemon=True)
        for s in servers
    ]
    for t in threads:
        t.start()

    print("偶影 %s · http://%s:%d · 网关 %s · 数据 %s" % (
        VERSION, args.host, args.port,
        GATEWAY_PREFIX if socket_path else "未启用", args.data), flush=True)
    try:
        while not stop.wait(0.5):
            pass
    finally:
        for s in servers:
            try:
                s.shutdown()
            except Exception:
                pass
        for s in servers:
            try:
                s.server_close()
            except Exception:
                pass
        if socket_path:
            try:
                os.unlink(socket_path)
            except OSError:
                pass
        app.close()
        print("已停止", flush=True)


if __name__ == "__main__":
    main()
