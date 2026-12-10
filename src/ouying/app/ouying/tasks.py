"""持久化转存任务队列 + 后台 worker（纯标准库）。"""

from __future__ import annotations

import json
import sqlite3
import threading
import time
import traceback
import uuid

from quark import QuarkAuthError, QuarkClient, QuarkError

STATUSES = ("queued", "running", "success", "failed", "canceled")
ACTIVE = ("queued", "running", "success")


class TaskStore:
    def __init__(self, path: str):
        self.path = path
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(path, check_same_thread=False, timeout=15)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA synchronous=NORMAL")
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS tasks ("
            " id TEXT PRIMARY KEY,"
            " share_url TEXT NOT NULL,"
            " title TEXT NOT NULL DEFAULT '',"
            " poster TEXT NOT NULL DEFAULT '',"
            " save_path TEXT NOT NULL DEFAULT '/',"
            " status TEXT NOT NULL DEFAULT 'queued',"
            " progress INTEGER NOT NULL DEFAULT 0,"
            " message TEXT NOT NULL DEFAULT '',"
            " result TEXT NOT NULL DEFAULT '{}',"
            " created REAL NOT NULL,"
            " updated REAL NOT NULL)"
        )
        self._conn.execute("CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status, created)")
        self._conn.commit()

    # —— 基础 ——

    @staticmethod
    def _row(row: sqlite3.Row) -> dict:
        d = dict(row)
        try:
            d["result"] = json.loads(d.get("result") or "{}")
        except ValueError:
            d["result"] = {}
        return d

    def get(self, task_id: str) -> dict | None:
        with self._lock:
            row = self._conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return self._row(row) if row else None

    def list(self, status: str | None = None, limit: int = 100) -> list[dict]:
        limit = max(1, min(500, int(limit)))
        with self._lock:
            if status in STATUSES:
                rows = self._conn.execute(
                    "SELECT * FROM tasks WHERE status = ? ORDER BY created DESC LIMIT ?",
                    (status, limit),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM tasks ORDER BY created DESC LIMIT ?", (limit,)
                ).fetchall()
        return [self._row(r) for r in rows]

    def stats(self) -> dict:
        with self._lock:
            rows = self._conn.execute(
                "SELECT status, COUNT(*) AS n FROM tasks GROUP BY status"
            ).fetchall()
        out = {s: 0 for s in STATUSES}
        for r in rows:
            out[r["status"]] = r["n"]
        out["total"] = sum(out[s] for s in STATUSES)
        return out

    # —— 写入 ——

    def add(self, share_url: str, title: str, poster: str,
            save_path: str) -> tuple[dict, bool]:
        """返回 (task, created)。同 share_url + save_path 的活跃/成功任务直接复用。"""
        now = time.time()
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM tasks WHERE share_url = ? AND save_path = ?"
                " AND status IN ('queued','running','success')"
                " ORDER BY created DESC LIMIT 1",
                (share_url, save_path),
            ).fetchone()
            if row:
                return self._row(row), False
            task_id = uuid.uuid4().hex[:16]
            self._conn.execute(
                "INSERT INTO tasks (id, share_url, title, poster, save_path,"
                " status, progress, message, result, created, updated)"
                " VALUES (?, ?, ?, ?, ?, 'queued', 0, '排队中', '{}', ?, ?)",
                (task_id, share_url, title, poster, save_path, now, now),
            )
            self._conn.commit()
            row = self._conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return self._row(row), True

    def update(self, task_id: str, **fields) -> dict | None:
        allowed = {"status", "progress", "message", "result"}
        sets = []
        args = []
        for k, v in fields.items():
            if k not in allowed:
                continue
            if k == "result" and not isinstance(v, str):
                v = json.dumps(v, ensure_ascii=False, separators=(",", ":"))
            sets.append("%s = ?" % k)
            args.append(v)
        if not sets:
            return self.get(task_id)
        sets.append("updated = ?")
        args.append(time.time())
        args.append(task_id)
        with self._lock:
            self._conn.execute("UPDATE tasks SET %s WHERE id = ?" % ", ".join(sets), args)
            self._conn.commit()
        return self.get(task_id)

    def claim_next(self) -> dict | None:
        with self._lock:
            try:
                self._conn.execute("BEGIN IMMEDIATE")
                row = self._conn.execute(
                    "SELECT * FROM tasks WHERE status = 'queued' ORDER BY created ASC LIMIT 1"
                ).fetchone()
                if not row:
                    self._conn.commit()
                    return None
                self._conn.execute(
                    "UPDATE tasks SET status = 'running', message = '开始转存',"
                    " progress = MAX(progress, 3), updated = ? WHERE id = ?",
                    (time.time(), row["id"]),
                )
                self._conn.commit()
                row = self._conn.execute("SELECT * FROM tasks WHERE id = ?", (row["id"],)).fetchone()
                return self._row(row)
            except Exception:
                self._conn.rollback()
                raise

    def retry(self, task_id: str) -> dict | None:
        with self._lock:
            self._conn.execute(
                "UPDATE tasks SET status = 'queued', progress = 0,"
                " message = '重新排队', updated = ? WHERE id = ? AND status = 'failed'",
                (time.time(), task_id),
            )
            self._conn.commit()
        return self.get(task_id)

    def cancel(self, task_id: str) -> dict | None:
        with self._lock:
            self._conn.execute(
                "UPDATE tasks SET status = 'canceled', message = '已取消', updated = ?"
                " WHERE id = ? AND status = 'queued'",
                (time.time(), task_id),
            )
            self._conn.commit()
        return self.get(task_id)

    def delete(self, task_id: str) -> bool:
        """删除一条已结束的任务记录；排队中/转存中的不允许直接删。"""
        with self._lock:
            row = self._conn.execute(
                "SELECT status FROM tasks WHERE id = ?", (task_id,)
            ).fetchone()
            if not row or row["status"] in ("queued", "running"):
                return False
            self._conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            self._conn.commit()
            return True

    def clear_finished(self) -> int:
        with self._lock:
            cur = self._conn.execute(
                "DELETE FROM tasks WHERE status IN ('success', 'failed', 'canceled')"
            )
            self._conn.commit()
            return cur.rowcount

    def recover(self) -> int:
        """应用重启时把中断的 running 重新排队；转存本身是幂等的。"""
        with self._lock:
            cur = self._conn.execute(
                "UPDATE tasks SET status = 'queued', progress = 0,"
                " message = '应用重启，重新排队', updated = ? WHERE status = 'running'",
                (time.time(),),
            )
            self._conn.commit()
            return cur.rowcount

    def close(self):
        with self._lock:
            self._conn.close()


def run_quark(task: dict, cookie: str, progress) -> dict:
    client = QuarkClient(cookie)
    return client.save_share(task["share_url"], task["save_path"], progress)


class TaskWorker(threading.Thread):
    def __init__(self, store: TaskStore, cookie_getter, runner=None):
        super().__init__(daemon=True, name="ouying-tasks")
        self.store = store
        self.cookie_getter = cookie_getter
        self.runner = runner or run_quark
        self.stop_event = threading.Event()

    def stop(self):
        self.stop_event.set()

    def run(self):
        while not self.stop_event.is_set():
            task = self.store.claim_next()
            if not task:
                self.stop_event.wait(0.8)
                continue
            try:
                cookie = (self.cookie_getter() or "").strip()
                if not cookie:
                    raise QuarkAuthError("未登录夸克，请先在设置里保存 Cookie")
                result = self.runner(task, cookie, self._progress(task["id"]))
                saved = result.get("saved") or []
                skipped = result.get("skipped") or []
                verified = result.get("verified", True)
                if saved:
                    msg = "已转存 %d 个文件" % len(saved)
                    if skipped:
                        msg += "，跳过 %d 个已存在" % len(skipped)
                    if not verified:
                        msg += "（回读暂未看到，稍后在夸克确认）"
                elif skipped:
                    msg = "已存在 %d 个文件，未重复转存" % len(skipped)
                else:
                    msg = "完成"
                self.store.update(
                    task["id"], status="success", progress=100,
                    message=msg, result=result,
                )
            except QuarkError as e:
                self.store.update(
                    task["id"], status="failed",
                    message=e.message or "转存失败",
                )
            except Exception as e:
                traceback.print_exc()
                self.store.update(
                    task["id"], status="failed",
                    message="内部错误：%s" % e,
                )

    def _progress(self, task_id: str):
        def cb(percent: int, message: str):
            self.store.update(
                task_id, progress=max(0, min(99, int(percent))),
                message=message or "",
            )
        return cb
