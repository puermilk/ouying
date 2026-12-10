import os
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src", "ouying", "app"))

from quark import QuarkError  # noqa: E402
from tasks import TaskStore, TaskWorker  # noqa: E402


def wait_for(fn, timeout=5):
    start = time.time()
    while time.time() - start < timeout:
        if fn():
            return True
        time.sleep(0.05)
    return False


class TaskStoreTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="ouying-tasks-")
        self.store = TaskStore(os.path.join(self.dir, "tasks.db"))

    def tearDown(self):
        self.store.close()

    def test_add_and_dedupe(self):
        t, created = self.store.add("https://pan.quark.cn/s/a", "片名", "", "/影视")
        self.assertTrue(created)
        again, created2 = self.store.add("https://pan.quark.cn/s/a", "片名", "", "/影视")
        self.assertFalse(created2)
        self.assertEqual(t["id"], again["id"])

    def test_claim_update_retry_cancel(self):
        t, _ = self.store.add("https://pan.quark.cn/s/a", "片名", "", "/影视")
        claimed = self.store.claim_next()
        self.assertEqual(claimed["status"], "running")
        self.store.update(t["id"], status="failed", message="坏了")
        self.assertEqual(self.store.get(t["id"])["message"], "坏了")
        self.store.retry(t["id"])
        self.assertEqual(self.store.get(t["id"])["status"], "queued")
        self.store.cancel(t["id"])
        self.assertEqual(self.store.get(t["id"])["status"], "canceled")
        self.assertEqual(self.store.stats()["canceled"], 1)

    def test_delete_and_clear(self):
        t1, _ = self.store.add("https://pan.quark.cn/s/a", "成功", "", "/影视")
        t2, _ = self.store.add("https://pan.quark.cn/s/b", "失败", "", "/影视")
        t3, _ = self.store.add("https://pan.quark.cn/s/c", "排队", "", "/影视")
        self.store.update(t1["id"], status="success")
        self.store.update(t2["id"], status="failed")
        self.assertTrue(self.store.delete(t1["id"]))
        self.assertIsNone(self.store.get(t1["id"]))
        self.assertFalse(self.store.delete(t3["id"]))
        self.assertFalse(self.store.delete("missing"))
        self.assertEqual(self.store.clear_finished(), 1)
        self.assertEqual(self.store.stats()["queued"], 1)
        self.assertEqual(self.store.stats()["success"], 0)

    def test_recover_running(self):
        t, _ = self.store.add("https://pan.quark.cn/s/a", "片名", "", "/影视")
        self.store.claim_next()
        self.assertEqual(self.store.get(t["id"])["status"], "running")
        self.store.recover()
        self.assertEqual(self.store.get(t["id"])["status"], "queued")


class TaskWorkerTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="ouying-worker-")
        self.store = TaskStore(os.path.join(self.dir, "tasks.db"))

    def tearDown(self):
        self.store.close()

    def _run(self, runner, cookie="cookie"):
        self.store.add("https://pan.quark.cn/s/a", "片名", "", "/影视")
        worker = TaskWorker(self.store, lambda: cookie, runner=runner)
        worker.start()
        ok = wait_for(lambda: self.store.list()[0]["status"] in ("success", "failed"), 6)
        worker.stop()
        worker.join(3)
        self.assertTrue(ok)
        return self.store.list()[0]

    def test_success(self):
        def runner(task, cookie, progress):
            progress(50, "转存中")
            return {"saved": ["a.mp4"], "skipped": [], "verified": True}
        task = self._run(runner)
        self.assertEqual(task["status"], "success")
        self.assertIn("已转存 1 个文件", task["message"])
        self.assertEqual(task["progress"], 100)

    def test_failure(self):
        def runner(task, cookie, progress):
            raise QuarkError("分享已失效")
        task = self._run(runner)
        self.assertEqual(task["status"], "failed")
        self.assertIn("分享已失效", task["message"])

    def test_no_cookie(self):
        def runner(task, cookie, progress):
            return {"saved": [], "skipped": [], "verified": True}
        task = self._run(runner, cookie="")
        self.assertEqual(task["status"], "failed")
        self.assertIn("未登录", task["message"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
