"""wogg.net 抓取与解析 —— 纯 Python 标准库。

边界：本模块只负责「把 HTML 变成结构化数据」，不碰缓存、HTTP 路由和 UI。
所有解析器都可以用 tests/fixtures 离线测试。
"""

from __future__ import annotations

import gzip
import re
import ssl
import zlib
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urljoin, urlparse
from urllib.request import Request, urlopen

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15"
)
REFERER = "https://www.wogg.net/"
MAX_BYTES = 6 * 1024 * 1024

CATEGORIES = [
    {"id": "movie", "name": "玩偶电影", "short": "电影", "wogg": "1",
     "url": "https://www.wogg.net/vodtype/1.html"},
    {"id": "series", "name": "玩偶剧集", "short": "剧集", "wogg": "2",
     "url": "https://www.wogg.net/vodtype/2.html"},
    {"id": "premium", "name": "臻彩视界", "short": "臻彩", "wogg": "44",
     "url": "https://www.wogg.net/vodtype/44.html"},
    {"id": "short", "name": "短漫剧", "short": "短漫剧", "wogg": "6",
     "url": "https://www.wogg.net/vodtype/6.html"},
    {"id": "anime", "name": "动漫", "short": "动漫", "wogg": "3",
     "url": "https://www.wogg.net/vodtype/3.html"},
    {"id": "variety", "name": "综艺", "short": "综艺", "wogg": "4",
     "url": "https://www.wogg.net/vodtype/4.html"},
    {"id": "doc", "name": "纪录片", "short": "纪录片", "wogg": "46",
     "url": "https://www.wogg.net/vodtype/46.html"},
    {"id": "music", "name": "音乐", "short": "音乐", "wogg": "5",
     "url": "https://www.wogg.net/vodtype/5.html"},
]
CAT_BY_ID = {c["id"]: c for c in CATEGORIES}

NETDISK = [
    ("quark.cn", "quark", "夸克网盘"),
    ("aliyundrive.com", "ali", "阿里云盘"),
    ("alipan.com", "ali", "阿里云盘"),
    ("pan.baidu.com", "baidu", "百度网盘"),
    ("115.com", "115", "115 网盘"),
    ("xunlei.com", "xunlei", "迅雷云盘"),
    ("uc.cn", "uc", "UC 网盘"),
    ("cloud.189.cn", "tianyi", "天翼云盘"),
    ("123pan.com", "123", "123 云盘"),
]


class SourceError(Exception):
    """源站不可用、页面结构变了、或内容无法解析。"""


class BlockedError(SourceError):
    """被 Cloudflare / 风控拦截。"""


# ── 极简 DOM ─────────────────────────────────────────────────


VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
SKIP_TAGS = {"script", "style", "noscript"}


class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag: str, attrs: dict, parent: "Node | None" = None):
        self.tag = tag
        self.attrs = attrs
        self.children = []
        self.parent = parent

    def __repr__(self):
        return "<%s %s>" % (self.tag, " ".join("%s=%r" % kv for kv in self.attrs.items()))


class _TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {})
        self.stack = [self.root]
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        node = Node(tag, {k.lower(): (v or "") for k, v in attrs}, self.stack[-1])
        self.stack[-1].children.append(node)
        if tag in SKIP_TAGS:
            self.skip += 1
        if tag not in VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        tag = tag.lower()
        node = Node(tag, {k.lower(): (v or "") for k, v in attrs}, self.stack[-1])
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag):
        tag = tag.lower()
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                if tag in SKIP_TAGS and self.skip:
                    self.skip -= 1
                del self.stack[i:]
                return

    def handle_data(self, data):
        if not self.skip and data:
            self.stack[-1].children.append(data)


def parse_html(html: str) -> Node:
    builder = _TreeBuilder()
    builder.feed(html)
    builder.close()
    return builder.root


def _classes(node: Node) -> list[str]:
    return (node.attrs.get("class") or "").split()


def find_all(node: Node, tag: str | None = None, cls: str | None = None) -> list[Node]:
    out = []
    stack = [node]
    while stack:
        cur = stack.pop()
        if isinstance(cur, Node):
            if (tag is None or cur.tag == tag) and (cls is None or cls in _classes(cur)):
                out.append(cur)
            stack.extend(reversed(cur.children))
    return out


def find(node: Node, tag: str | None = None, cls: str | None = None) -> Node | None:
    for cur in find_all(node, tag, cls) if node is not None else []:
        return cur
    return None


def text_of(node: Node | str | None) -> str:
    if node is None:
        return ""
    if isinstance(node, str):
        return node
    parts = []
    for child in node.children:
        if isinstance(child, str):
            parts.append(child)
        else:
            parts.append(text_of(child))
    return re.sub(r"[\s\xa0]+", " ", "".join(parts)).strip()


def attr(node: Node | None, name: str) -> str:
    return (node.attrs.get(name) or "").strip() if node is not None else ""


def _first_href(node: Node) -> str:
    for a in find_all(node, "a"):
        href = attr(a, "href")
        if href:
            return href
    return ""


def _poster(node: Node) -> str:
    img = find(node, "img")
    if img is None:
        return ""
    for key in ("data-src", "data-original", "data-url", "src"):
        url = attr(img, key)
        if url and not url.startswith("data:"):
            return url
    return ""


def _vod_id(href: str) -> str:
    m = re.search(r"/voddetail/(\d+)\.html", href or "")
    return m.group(1) if m else ""


def _clean_title(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


# ── 列表页 ───────────────────────────────────────────────────


def parse_item(div: Node) -> dict | None:
    href = _first_href(div)
    vid = _vod_id(href)
    if not vid:
        return None

    title_node = find(div, "div", "video-name")
    title = text_of(title_node) if title_node is not None else ""
    if not title:
        title_node = find(div, "div", "module-item-title")
        title = text_of(title_node) if title_node is not None else ""
    if not title:
        a = find(div, "a")
        title = attr(a, "title") or text_of(a)
    title = _clean_title(title)
    if not title:
        return None

    caption = find(div, "div", "module-item-caption")
    spans = [text_of(s) for s in find_all(caption, "span")] if caption is not None else []
    year = next((s for s in spans if re.fullmatch(r"\d{4}", s)), "")
    cat = text_of(find(div, "span", "video-class"))
    area = ""
    if cat:
        for s in spans:
            if s and s != cat and s != year:
                area = s
                break
    elif spans:
        area = spans[-1]

    actors_raw = text_of(find(div, "div", "video-tag"))
    actors = [a for a in re.split(r"\s+", actors_raw) if a and a != "&nbsp;"][:6]

    return {
        "id": vid,
        "title": title,
        "poster": _poster(div),
        "year": year,
        "cat": cat,
        "catId": "",
        "area": area,
        "actors": actors,
        "desc": text_of(find(div, "div", "video-text")),
        "remarks": text_of(find(div, "div", "module-item-text")),
        "genres": [],
        "rating": None,
        "episodes": None,
        "updated": "",
        "demo": False,
    }


def parse_items_in(container: Node) -> list[dict]:
    seen = set()
    out = []
    for div in find_all(container, "div", "module-item"):
        item = parse_item(div)
        if item and item["id"] not in seen:
            seen.add(item["id"])
            out.append(item)
    return out


def parse_list(html: str) -> list[dict]:
    return parse_items_in(parse_html(html))


def parse_search_item(div: Node) -> dict | None:
    href = _first_href(div)
    vid = _vod_id(href)
    if not vid:
        return None
    h3 = find(div, "h3")
    a = find(h3, "a") if h3 is not None else None
    title = _clean_title(attr(a, "title") or text_of(h3 or a))
    if not title:
        return None
    aux = find(div, "div", "video-info-aux")
    tags = [text_of(x) for x in find_all(aux, "a")] if aux is not None else []
    tags = [t for t in tags if t]
    cat = tags[0] if tags else ""
    year = next((t for t in tags if re.fullmatch(r"\d{4}", t)), "")
    area = next((t for t in tags if any(x in t for x in ("中国大陆", "中国", "美国", "日本", "韩国", "香港", "台湾", "英国", "法国"))), "")
    actors = []
    for row in find_all(div, "div", "video-info-items"):
        label = text_of(find(row, "span", "video-info-itemtitle")).rstrip("：:")
        if label == "主演":
            actors = [x for x in re.split(r"[\s/、,，]+", text_of(find(row, "div", "video-info-item"))) if x][:8]
            break
    return {
        "id": vid,
        "title": title,
        "poster": _poster(div),
        "year": year,
        "cat": cat,
        "catId": "",
        "area": area,
        "actors": actors,
        "desc": text_of(find(div, "div", "video-info-content")),
        "remarks": text_of(find(div, "a", "video-serial")),
        "genres": [],
        "rating": None,
        "episodes": None,
        "updated": "",
        "demo": False,
    }


def parse_search(html: str) -> list[dict]:
    root = parse_html(html)
    seen = set()
    out = []
    for div in find_all(root, "div", "module-search-item"):
        item = parse_search_item(div)
        if item and item["id"] not in seen:
            seen.add(item["id"])
            out.append(item)
    if out:
        return out
    return parse_items_in(root)


def parse_banners(html: str) -> list[dict]:
    root = parse_html(html)
    out = []
    seen = set()
    for a in find_all(root, "a", "banner"):
        href = attr(a, "href")
        vid = _vod_id(href)
        if not vid or vid in seen:
            continue
        style = attr(a, "style")
        m = re.search(r"url\((['\"]?)(.*?)\1\)", style)
        poster = m.group(2).strip() if m else ""
        gate = text_of(find(a, "p", "gate"))
        name = text_of(find(a, "p", "name"))
        info = text_of(find(a, "p", "info"))
        if not name:
            continue
        seen.add(vid)
        out.append({
            "id": vid, "title": name, "poster": poster, "cat": gate,
            "catId": "", "year": "", "area": "", "actors": [],
            "desc": "", "remarks": info, "genres": [], "rating": None,
            "episodes": None, "updated": "", "demo": False,
        })
    return out


def parse_home(html: str) -> dict:
    root = parse_html(html)
    banners = parse_banners(html)
    sections = []
    seen_titles = set()
    all_items = {}
    for module in find_all(root, "div", "module"):
        heading = find(module, "h2", "module-title") or find(module, "div", "module-title")
        title = text_of(heading)
        if not title or title in seen_titles:
            continue
        # 「最新影片」有 9 个 tab，只取当前选中的那一个列表
        selected = [l for l in find_all(module, "div", "module-list") if "selected" in _classes(l)]
        container = selected[0] if selected else module
        items = parse_items_in(container)
        if not items:
            continue
        # 去掉模块里重复 tab 的重复项
        seen_titles.add(title)
        sections.append({"title": title, "items": items})
        for item in items:
            all_items.setdefault(item["id"], item)

    # banner 与列表项合并：优先用竖版海报，banner 的横图作为 backdrop
    list_by_id = all_items
    featured = []
    for b in banners:
        base = dict(list_by_id.get(b["id"], {}))
        poster = base.get("poster", "")
        base.update({k: v for k, v in b.items() if v})
        base["backdrop"] = b["poster"]
        base["poster"] = poster or b["poster"]
        featured.append(base)

    return {
        "banners": banners,
        "featured": featured[0] if featured else (next(iter(all_items.values())) if all_items else None),
        "sections": sections,
        "items": list(all_items.values()),
    }


# ── 片库筛选 ─────────────────────────────────────────────────


def parse_filters(html: str) -> dict:
    root = parse_html(html)
    filters = {"genre": [], "year": [], "letter": [], "sort": []}
    for box in find_all(root, "div", "library-box"):
        links = find_all(box, "a", "library-item")
        if not links:
            continue
        first = links[0]
        label = text_of(first)
        box_text = text_of(box)
        if "排序" in label or "排序" in box_text:
            key = "sort"
        elif "剧情" in label or "类型" in label:
            key = "genre"
        elif "时间" in label:
            key = "year"
        elif "字母" in label:
            key = "letter"
        else:
            continue

        values = []
        if key == "sort":
            for a in links:
                href = attr(a, "href")
                name = text_of(a)
                if not href or not name:
                    continue
                name = re.sub(r"排序$", "", name).replace("按", "") or name
                values.append({"label": name, "url": href})
        else:
            values.append({"label": "全部", "url": attr(first, "href")})
            for a in links:
                if a is first:
                    continue
                href = attr(a, "href")
                name = text_of(a)
                if not href or not name:
                    continue
                values.append({"label": name, "url": href})

        if values and not filters[key]:
            filters[key] = values
    return filters


def parse_pages(html: str) -> int:
    root = parse_html(html)
    pages = 1
    for a in find_all(root, "a", "page-number"):
        txt = text_of(a).strip()
        href = attr(a, "href")
        if txt.isdigit():
            pages = max(pages, int(txt))
        if txt in ("尾页", "末页"):
            m = re.search(r"(\d+)[^\d]*\.html$", href)
            if m:
                pages = max(pages, int(m.group(1)))
    return pages


# ── 详情页 ───────────────────────────────────────────────────


def _netdisk(url: str) -> tuple[str, str]:
    host = (urlparse(url).hostname or "").lower()
    for suffix, key, name in NETDISK:
        if host == suffix or host.endswith("." + suffix):
            return key, name
    return "other", "网盘"


def parse_sources(html: str) -> list[dict]:
    root = parse_html(html)
    out = []
    seen = set()
    for row in find_all(root, "div", "module-row-one"):
        link = None
        for a in find_all(row, "a"):
            url = attr(a, "data-clipboard-text") or attr(a, "href")
            if url.startswith("http") and url not in seen:
                link = (a, url)
                break
        if not link:
            continue
        a, url = link
        seen.add(url)
        name = text_of(find(row, "h4")) or attr(a, "title") or _netdisk(url)[1]
        key, label = _netdisk(url)
        out.append({
            "type": key,
            "name": label,
            "title": name,
            "url": url,
            "demo": False,
        })
    order = {"quark": 0, "ali": 1, "baidu": 2}
    out.sort(key=lambda s: (order.get(s["type"], 9), s["name"]))
    return out


def parse_detail(html: str, vid: str = "") -> dict:
    root = parse_html(html)
    h1 = find(root, "h1", "page-title")
    title = text_of(h1)
    if not title:
        raise SourceError("详情页没有标题，页面结构可能变了")

    poster = ""
    hero = find(root, "div", "module-item-pic")
    if hero is not None:
        poster = _poster(hero)

    info = {}
    for row in find_all(root, "div", "video-info-items"):
        label = text_of(find(row, "span", "video-info-itemtitle")).rstrip("：:")
        value = text_of(find(row, "div", "video-info-item"))
        if label and value and label not in info:
            info[label] = value

    aux = find(root, "div", "video-info-aux")
    tags = [text_of(a) for a in find_all(aux, "a")] if aux is not None else []
    tags = [t for t in tags if t]
    cat = tags[0] if tags else ""
    year = info.get("年代", "") or next((t for t in tags if re.fullmatch(r"\d{4}", t)), "")
    area = next((t for t in tags if any(x in t for x in ("中国大陆", "中国", "美国", "日本", "韩国", "香港", "台湾", "英国", "法国"))), "")
    genres = [t for t in tags if t not in (cat, year, area) and t not in ("/",)]

    plot_node = find(root, "p", "sqjj_a") or find(root, "p", "zkjj_a")
    desc = text_of(plot_node)
    desc = re.sub(r"\[(展开全部|收起部分)\]", "", desc).strip()

    actors = []
    if info.get("主演"):
        actors = [a for a in re.split(r"[\s/、,，]+", info["主演"]) if a][:12]

    sources = parse_sources(html)

    related = []
    seen = set()
    for item in parse_items_in(root):
        if item["id"] == vid or item["id"] in seen:
            continue
        seen.add(item["id"])
        related.append(item)
        if len(related) >= 12:
            break

    item = {
        "id": vid or _vod_id(attr(h1, "href")) or "",
        "title": title,
        "poster": poster,
        "year": year,
        "cat": cat,
        "catId": "",
        "area": area,
        "actors": actors,
        "desc": desc,
        "remarks": info.get("备注", ""),
        "genres": genres[:8],
        "rating": None,
        "episodes": None,
        "updated": "",
        "director": info.get("导演", ""),
        "sources": sources,
        "related": related,
        "demo": False,
    }
    return item


# ── 抓取 ─────────────────────────────────────────────────────


def _decode(raw: bytes, content_type: str) -> str:
    charset = ""
    m = re.search(r"charset=([\w-]+)", content_type or "", re.I)
    if m:
        charset = m.group(1)
    if not charset:
        head = raw[:2048].decode("ascii", "ignore")
        m = re.search(r"charset=[\"']?([\w-]+)", head, re.I)
        if m:
            charset = m.group(1)
    for enc in (charset, "utf-8", "gb18030"):
        if not enc:
            continue
        try:
            return raw.decode(enc)
        except (LookupError, UnicodeDecodeError):
            continue
    return raw.decode("utf-8", "replace")


def fetch_text(url: str, timeout: float = 20, referer: str = REFERER) -> str:
    req = Request(url, headers={
        "User-Agent": UA,
        "Referer": referer,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.6",
        "Accept-Encoding": "gzip, deflate",
    })
    try:
        with urlopen(req, timeout=timeout, context=ssl.create_default_context()) as resp:
            raw = resp.read(MAX_BYTES)
            enc = (resp.headers.get("Content-Encoding") or "").lower()
            if enc == "gzip":
                raw = gzip.decompress(raw)
            elif enc == "deflate":
                try:
                    raw = zlib.decompress(raw)
                except zlib.error:
                    raw = zlib.decompress(raw, -zlib.MAX_WBITS)
            text = _decode(raw, resp.headers.get("Content-Type", ""))
    except HTTPError as e:
        if e.code in (403, 429, 503):
            raise BlockedError("源站返回 %s，可能被 Cloudflare 拦截" % e.code) from e
        raise SourceError("源站返回 %s" % e.code) from e
    except (URLError, TimeoutError, OSError) as e:
        raise SourceError("连接源站失败：%s" % e) from e

    lowered = text[:4000].lower()
    if "challenge-platform" in lowered or "just a moment" in lowered:
        raise BlockedError("源站返回 Cloudflare 质询页")
    return text


def fetch_bytes(url: str, timeout: float = 25, referer: str = REFERER,
                max_bytes: int = 8 * 1024 * 1024) -> tuple[bytes, str]:
    host = (urlparse(url).hostname or "").lower()
    if "douban" in host:
        referer = "https://movie.douban.com/"
    req = Request(url, headers={
        "User-Agent": UA,
        "Referer": referer,
        "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
        "Accept-Encoding": "identity",
    })
    try:
        with urlopen(req, timeout=timeout, context=ssl.create_default_context()) as resp:
            raw = resp.read(max_bytes + 1)
            ctype = (resp.headers.get("Content-Type") or "application/octet-stream").split(";")[0].strip().lower()
    except HTTPError as e:
        raise SourceError("图片返回 %s" % e.code) from e
    except (URLError, TimeoutError, OSError) as e:
        raise SourceError("下载图片失败：%s" % e) from e
    if len(raw) > max_bytes:
        raise SourceError("图片超过大小限制")
    if not ctype.startswith("image/"):
        raise SourceError("不是图片：%s" % ctype)
    return raw, ctype


class WoggSource:
    """按镜像顺序抓取；成功过的镜像会优先复用。"""

    def __init__(self, mirrors: list[str], timeout: float = 20):
        self.mirrors = [m.rstrip("/") for m in mirrors if m.startswith("http")]
        if not self.mirrors:
            raise ValueError("至少需要一个镜像")
        self.timeout = timeout
        self.active = self.mirrors[0]

    def _order(self) -> list[str]:
        return [self.active] + [m for m in self.mirrors if m != self.active]

    def get(self, path: str) -> str:
        errors = []
        for base in self._order():
            try:
                text = fetch_text(base + path, self.timeout)
                self.active = base
                return text
            except SourceError as e:
                errors.append("%s: %s" % (base, e))
        raise SourceError("；".join(errors[-2:]) or "所有镜像都不可用")

    # —— 页面 ——

    def home(self) -> dict:
        return parse_home(self.get("/"))

    def browse(self, cat: str, page: int = 1, filters: dict | None = None) -> dict:
        c = CAT_BY_ID.get(cat)
        if not c:
            raise SourceError("未知分类：%s" % cat)
        filters = filters or {}
        base_html = None
        url_path = show_url(c["wogg"], page)
        selected = {}
        for key in ("genre", "year", "letter", "sort"):
            value = (filters.get(key) or "").strip()
            if value and value not in ("全部", "时间", "默认"):
                if base_html is None:
                    base_html = self.get(show_url(c["wogg"], 1))
                    available = parse_filters(base_html)
                for opt in available.get(key, []):
                    if opt["label"] == value:
                        url_path = opt["url"]
                        selected[key] = value
                        page = 1
                        break
        html = base_html if (base_html is not None and url_path == show_url(c["wogg"], 1)) else None
        if html is None:
            html = self.get(url_path)
        filters_data = parse_filters(html)
        items = parse_items_in(parse_html(html))
        for item in items:
            item["catId"] = cat
            if not item["cat"]:
                item["cat"] = c["short"]
        return {
            "cat": cat,
            "page": page,
            "pages": parse_pages(html),
            "items": items,
            "filters": filters_data,
            "selected": selected,
        }

    def search(self, q: str) -> dict:
        q = (q or "").strip()
        if not q:
            return {"query": q, "items": []}
        path = "/vodsearch/-------------.html?wd=" + quote(q, safe="")
        html = self.get(path)
        items = parse_search(html)
        return {"query": q, "items": items}

    def detail(self, vid: str) -> dict:
        if not re.fullmatch(r"\d+", vid or ""):
            raise SourceError("无效的影片 id")
        html = self.get("/voddetail/%s.html" % vid)
        item = parse_detail(html, vid)
        # 详情页的分类 id 通过标题反查
        for c in CATEGORIES:
            if c["short"] == item["cat"] or c["name"] == item["cat"]:
                item["catId"] = c["id"]
                break
        return item


def show_url(wogg_id: str, page: int = 1) -> str:
    if page <= 1:
        return "/vodshow/%s-----------.html" % wogg_id
    return "/vodshow/%s--------%d---.html" % (wogg_id, page)


def image_allowed(url: str) -> bool:
    try:
        p = urlparse(url)
    except ValueError:
        return False
    if p.scheme not in ("http", "https"):
        return False
    host = (p.hostname or "").lower()
    allowed = (
        "baidu.com", "bdimg.com", "doubanio.com", "douban.com", "sogoucdn.com",
        "qq.com", "qpic.cn", "iqiyipic.com", "hitv.com", "alicdn.com",
        "weserv.nl", "hhmage.com", "ffnews.cn", "bfp261112.com",
        "dmm.co.jp", "javbus.com", "imagehub.cc", "sinaimg.cn", "hdslb.com",
        "gimg0.baidu.com", "img1.doubanio.com", "img2.doubanio.com",
        "img3.doubanio.com", "img9.doubanio.com", "img07.sogoucdn.com",
    )
    return any(host == a or host.endswith("." + a) for a in allowed)
