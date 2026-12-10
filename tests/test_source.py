import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src", "ouying", "app"))

import source  # noqa: E402

FIX = os.path.join(ROOT, "tests", "fixtures")


def read(name):
    with open(os.path.join(FIX, name), encoding="utf-8", errors="ignore") as f:
        return f.read()


class HomeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = source.parse_home(read("home.html"))

    def test_banners(self):
        self.assertEqual(len(self.data["banners"]), 8)
        self.assertTrue(self.data["featured"]["title"])

    def test_sections(self):
        titles = [s["title"] for s in self.data["sections"]]
        self.assertEqual(len(titles), 9)
        self.assertEqual(titles[0], "最新影片")
        for sec in self.data["sections"]:
            self.assertEqual(len(sec["items"]), 15, sec["title"])

    def test_unique_items(self):
        self.assertEqual(len(self.data["items"]), 120)


class ShowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = read("show6.html")
        cls.items = source.parse_list(cls.html)

    def test_items(self):
        self.assertEqual(len(self.items), 70)
        first = self.items[0]
        self.assertEqual(first["id"], "137085")
        self.assertEqual(first["title"], "笼中雀先下手为强")
        self.assertEqual(first["year"], "2026")
        self.assertEqual(first["cat"], "短漫剧")
        self.assertTrue(first["poster"].startswith("http"))

    def test_filters(self):
        f = source.parse_filters(self.html)
        self.assertEqual(len(f["genre"]), 18)
        self.assertEqual(f["genre"][0]["label"], "全部")
        self.assertEqual(len(f["year"]), 7)
        self.assertEqual(len(f["letter"]), 28)
        self.assertEqual([x["label"] for x in f["sort"]], ["时间", "人气", "评分"])

    def test_pages(self):
        self.assertEqual(source.parse_pages(self.html), 308)


class DetailTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.item = source.parse_detail(read("detail.html"), "137085")

    def test_meta(self):
        self.assertEqual(self.item["title"], "笼中雀先下手为强")
        self.assertEqual(self.item["year"], "2026")
        self.assertEqual(self.item["cat"], "短漫剧")
        self.assertEqual(self.item["area"], "中国大陆")
        self.assertEqual(self.item["remarks"], "全集完结")
        self.assertGreater(len(self.item["desc"]), 50)

    def test_sources(self):
        self.assertEqual(len(self.item["sources"]), 1)
        src = self.item["sources"][0]
        self.assertEqual(src["type"], "quark")
        self.assertTrue(src["url"].startswith("https://pan.quark.cn/s/"))

    def test_related(self):
        self.assertEqual(len(self.item["related"]), 12)
        self.assertNotIn("137085", [x["id"] for x in self.item["related"]])


class SearchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = source.parse_search(read("search.html"))

    def test_results(self):
        self.assertEqual(len(self.items), 25)
        self.assertEqual(self.items[0]["title"], "七龙珠超：比鲁斯")
        self.assertEqual(self.items[0]["year"], "2026")
        self.assertIn("野泽雅子", self.items[0]["actors"])


class UrlTest(unittest.TestCase):
    def test_show_url(self):
        self.assertEqual(source.show_url("6", 1), "/vodshow/6-----------.html")
        self.assertEqual(source.show_url("6", 2), "/vodshow/6--------2---.html")

    def test_image_allowed(self):
        self.assertTrue(source.image_allowed("https://gimg0.baidu.com/gimg/app=2001"))
        self.assertTrue(source.image_allowed("https://img1.doubanio.com/view/photo/s.jpg"))
        self.assertFalse(source.image_allowed("http://evil.example/x.jpg"))
        self.assertFalse(source.image_allowed("ftp://gimg0.baidu.com/x.jpg"))

    def test_netdisk(self):
        self.assertEqual(source._netdisk("https://pan.quark.cn/s/abc")[0], "quark")
        self.assertEqual(source._netdisk("https://www.aliyundrive.com/s/abc")[0], "ali")
        self.assertEqual(source._netdisk("https://pan.baidu.com/s/abc")[0], "baidu")
        self.assertEqual(source._netdisk("https://example.com/x")[0], "other")


if __name__ == "__main__":
    unittest.main(verbosity=2)
