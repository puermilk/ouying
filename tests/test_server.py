import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src", "ouying", "app"))

import server  # noqa: E402


def item(vid="1", title="测试影片", poster="https://gimg0.baidu.com/a.jpg", cat="短漫剧"):
    return {
        "id": vid, "title": title, "poster": poster, "year": "2026",
        "cat": cat, "catId": "", "area": "中国大陆", "actors": [],
        "desc": "", "remarks": "全集完结", "genres": [], "rating": None,
        "episodes": None, "updated": "", "demo": False,
    }


class FakeSource:
    def __init__(self):
        self.mirrors = ["https://mirror.example"]
        self.active = "https://mirror.example"
        self.calls = []

    def home(self):
        self.calls.append(("home",))
        return {
            "banners": [item("9", "横幅", "https://img1.doubanio.com/b.jpg")],
            "featured": item("9", "横幅", "https://img1.doubanio.com/b.jpg"),
            "sections": [{"title": "短漫剧", "items": [item("1"), item("2")]}],
        }

    def browse(self, cat, page, filters):
        self.calls.append((cat, page, filters))
        return {"cat": cat, "page": page, "pages": 3,
                "items": [item("1"), item("2")], "filters": {"genre": []},
                "selected": filters}

    def search(self, q):
        return {"query": q, "items": [item("3", "搜索结果")]}

    def detail(self, vid):
        x = item(vid, "详情")
        x["sources"] = [{"type": "quark", "name": "夸克网盘",
                         "title": "详情 - 玩偶哥哥",
                         "url": "https://pan.quark.cn/s/abc", "demo": False}]
        x["related"] = [item("4", "相关")]
        return x


class AppTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="ouying-app-")
        self.app = server.App(self.dir, start_worker=False)
        self.app.source = FakeSource()

    def tearDown(self):
        self.app.close()

    def test_resolve_db_php(self):
        url = "/db.php?url=https%3A%2F%2Fimg1.doubanio.com%2Fx.jpg"
        self.assertEqual(self.app._resolve_image_url(url),
                         "https://img1.doubanio.com/x.jpg")

    def test_proxy_relative(self):
        x = self.app.proxy_item(item(poster="/db.php?url=https://img1.doubanio.com/x.jpg"))
        self.assertEqual(x["posterOrigin"], "https://img1.doubanio.com/x.jpg")
        self.assertTrue(x["poster"].startswith("/api/img?u="))

    def test_home(self):
        d = self.app.home()
        self.assertEqual(len(d["sections"]), 1)
        self.assertEqual(d["featured"]["title"], "横幅")
        self.assertTrue(d["sections"][0]["items"][0]["poster"].startswith("/api/img?u="))

    def test_browse(self):
        d = self.app.browse("short", 2, {"genre": "都市"})
        self.assertEqual(d["cat"], "short")
        self.assertEqual(d["page"], 2)
        self.assertEqual(len(d["items"]), 2)
        self.assertTrue(all(x["catId"] == "short" for x in d["items"]))
        self.assertEqual(self.app.source.calls[-1], ("short", 2, {"genre": "都市"}))

    def test_search(self):
        d = self.app.search("龙珠")
        self.assertEqual(d["query"], "龙珠")
        self.assertEqual(d["items"][0]["title"], "搜索结果")

    def test_detail(self):
        d = self.app.detail("137085")
        self.assertEqual(d["title"], "详情")
        self.assertEqual(d["sources"][0]["type"], "quark")
        self.assertTrue(d["related"][0]["poster"].startswith("/api/img?u="))

    def test_settings_validation(self):
        with self.assertRaises(ValueError):
            self.app.save_settings({"savePath": "relative"})
        s = self.app.save_settings({"savePath": "/影视/测试"})
        self.assertEqual(s["savePath"], "/影视/测试")
        s2 = self.app.save_settings({"mirrors": ["https://a.example"]})
        self.assertNotIn("mirrors", s2)

    def test_cache_hit(self):
        self.app.home()
        self.app.source.calls.clear()
        self.app.home()
        self.assertEqual(self.app.source.calls, [])

    def test_public_settings_masks_cookie(self):
        self.app.settings["quark"] = {"cookie": "__uid=1; __pus=secret", "nickname": "我", "updated": 1}
        pub = self.app.public_settings()
        self.assertEqual(pub["quark"]["cookie"], "")
        self.assertTrue(pub["quark"]["cookie_set"])

    def test_task_requires_login(self):
        self.app.settings["quark"] = {"cookie": "", "nickname": "", "updated": 0}
        with self.assertRaises(server.QuarkAuthError):
            self.app.create_task({"share_url": "https://pan.quark.cn/s/abc"})

    def test_task_created_and_deduped(self):
        self.app.settings["quark"] = {"cookie": "__uid=1", "nickname": "我", "updated": 1}
        task, created = self.app.create_task({
            "share_url": "https://pan.quark.cn/s/abc",
            "save_path": "/影视/测试",
            "title": "片名",
        })
        self.assertTrue(created)
        self.assertEqual(task["status"], "queued")
        again, created2 = self.app.create_task({
            "share_url": "https://pan.quark.cn/s/abc",
            "save_path": "/影视/测试",
            "title": "片名",
        })
        self.assertFalse(created2)
        self.assertEqual(task["id"], again["id"])

    def test_quark_dirs_requires_login(self):
        self.app.settings["quark"] = {"cookie": "", "nickname": "", "updated": 0}
        with self.assertRaises(server.QuarkAuthError):
            self.app.quark_dirs("0")

    def test_clear_cache(self):
        self.app.cache.set("k", "x" * 100, 60)
        freed = self.app.clear_cache()
        self.assertGreater(freed, 0)
        self.assertEqual(self.app.cache.size(), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
