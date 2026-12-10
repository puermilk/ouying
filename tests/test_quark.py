import json
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src", "ouying", "app"))

from quark import (  # noqa: E402
    QuarkAuthError, QuarkClient, QuarkShareError,
)


class FakeQuark(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    saved = set()
    dir_exists = False
    share_files = [
        {"fid": "f1", "share_fid_token": "t1", "file_name": "第一集.mp4", "dir": False},
        {"fid": "f2", "share_fid_token": "t2", "file_name": "第二集.mp4", "dir": False},
    ]
    calls = []

    def log_message(self, *a):
        pass

    def _send(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        p = urlparse(self.path)
        self.calls.append(("GET", p.path, p.query))
        if p.path == "/account/info":
            cookie = self.headers.get("cookie") or ""
            if "__uid=expired" in cookie:
                self._send({"success": False, "data": None,
                            "code": "UNKNOWN_EXCEPTION", "msg": "cipherText is invalid!"})
            else:
                self._send({"success": True, "code": "OK",
                            "data": {"nickname": "测试用户", "member_type": "NORMAL"}})
        elif p.path == "/1/clouddrive/share/sharepage/detail":
            self._send({"status": 200, "code": 0, "data": {"list": self.share_files},
                        "metadata": {"_total": len(self.share_files)}})
        elif p.path == "/1/clouddrive/file/info/path_list":
            self._send({"status": 200, "code": 0,
                        "data": [{"file_path": "/影视/测试", "fid": "dir123"}] if self.dir_exists else []})
        elif p.path == "/1/clouddrive/file/sort":
            rows = [{"fid": "saved-" + n, "file_name": n, "dir": False} for n in sorted(self.saved)]
            self._send({"status": 200, "code": 0, "data": {"list": rows},
                        "metadata": {"_total": len(rows)}})
        elif p.path == "/1/clouddrive/task":
            self._send({"status": 200, "code": 0, "data": {"status": 2, "task_title": "转存"}})
        else:
            self._send({"status": 404, "code": 1, "message": "not found"}, 404)

    def do_POST(self):
        p = urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length) or b"{}")
        self.calls.append(("POST", p.path, body))
        if p.path == "/1/clouddrive/share/sharepage/token":
            if body.get("pwd_id") == "expired":
                self._send({"status": 200, "code": 41001, "message": "分享已失效"})
            else:
                self._send({"status": 200, "code": 0, "data": {"stoken": "stoken-1"}})
        elif p.path == "/1/clouddrive/file/info/path_list":
            self._send({"status": 200, "code": 0,
                        "data": [{"file_path": "/影视/测试", "fid": "dir123"}] if self.dir_exists else []})
        elif p.path == "/1/clouddrive/file":
            FakeQuark.dir_exists = True
            self._send({"status": 200, "code": 0, "data": {"fid": "dir123"}})
        elif p.path == "/1/clouddrive/share/sharepage/save":
            self.saved |= {x["file_name"] for x in self.share_files}
            self._send({"status": 200, "code": 0, "data": {"task_id": "task-1"}})
        else:
            self._send({"status": 404, "code": 1, "message": "not found"}, 404)


class QuarkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), FakeQuark)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def setUp(self):
        FakeQuark.saved = set()
        FakeQuark.dir_exists = False
        FakeQuark.calls = []
        self.client = QuarkClient(
            "__uid=123; __pus=abc",
            drive_base="http://127.0.0.1:%d" % self.port,
            account_url="http://127.0.0.1:%d/account/info" % self.port,
        )

    def test_account(self):
        info = self.client.account_info()
        self.assertEqual(info["nickname"], "测试用户")

    def test_auth_requires_uid(self):
        with self.assertRaises(QuarkAuthError):
            QuarkClient("__pus=abc").account_info()

    def test_expired_cookie_reports_puus(self):
        with self.assertRaises(QuarkAuthError) as ctx:
            QuarkClient("__uid=expired; __pus=x; __puus=y").account_info()
        self.assertIn("__puus", ctx.exception.message)

    def test_parse_url(self):
        pwd_id, pwd = QuarkClient.parse_share_url(
            "https://pan.quark.cn/s/abcdef123?pwd=9x7k")
        self.assertEqual(pwd_id, "abcdef123")
        self.assertEqual(pwd, "9x7k")

    def test_expired_share(self):
        with self.assertRaises(QuarkShareError):
            self.client.get_stoken("expired")

    def test_save_share(self):
        progress = []
        result = self.client.save_share(
            "https://pan.quark.cn/s/abcdef", "/影视/测试",
            progress=lambda p, m: progress.append(p),
        )
        self.assertEqual(result["saved"], ["第一集.mp4", "第二集.mp4"])
        self.assertEqual(result["skipped"], [])
        self.assertTrue(result["verified"])
        self.assertEqual(result["target_fid"], "dir123")
        self.assertEqual(progress[0], 8)
        self.assertEqual(progress[-1], 100)

    def test_idempotent(self):
        self.client.save_share("https://pan.quark.cn/s/abcdef", "/影视/测试")
        FakeQuark.calls = []
        result = self.client.save_share("https://pan.quark.cn/s/abcdef", "/影视/测试")
        self.assertEqual(result["saved"], [])
        self.assertEqual(sorted(result["skipped"]), ["第一集.mp4", "第二集.mp4"])
        self.assertFalse(any(c[0] == "POST" and c[1].endswith("/save") for c in FakeQuark.calls))

    def test_ensure_dir(self):
        fid = self.client.ensure_dir("/影视/测试")
        self.assertEqual(fid, "dir123")
        self.assertTrue(FakeQuark.dir_exists)
        self.assertEqual(self.client.ensure_dir("/"), "0")

    def test_qr_payload(self):
        p = self.client.qr_payload("tok123")
        self.assertIn("su.quark.cn", p)
        self.assertIn("token=tok123", p)
        self.assertIn("client_id=532", p)

    def test_qr_start(self):
        from unittest.mock import patch
        with patch.object(QuarkClient, "_request",
                          return_value={"status": 2000000,
                                        "data": {"members": {"token": "tok123"}}}):
            r = self.client.qr_start()
        self.assertEqual(r["token"], "tok123")
        self.assertIn("token=tok123", r["payload"])

    def test_qr_poll_waiting_and_expired(self):
        from unittest.mock import patch
        with patch.object(QuarkClient, "_request", return_value={"status": 50004001}):
            self.assertEqual(self.client.qr_poll("t")["status"], "waiting")
        with patch.object(QuarkClient, "_request", return_value={"status": 50004002}):
            self.assertEqual(self.client.qr_poll("t")["status"], "expired")

    def test_cipher_error_message(self):
        err = QuarkClient._map_error("cipherText is invalid!", "UNKNOWN_EXCEPTION", None)
        self.assertIsInstance(err, QuarkAuthError)
        self.assertIn("__puus", err.message)


if __name__ == "__main__":
    unittest.main(verbosity=2)
