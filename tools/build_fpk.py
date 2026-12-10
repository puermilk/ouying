#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""偶影（ouying）FPK 打包脚本 —— x86 / arm 双包，共用一份纯 Python 载荷。

用法：
    python3 tools/build_fpk.py 0.1.0                  # 同时产出 x86 与 arm
    python3 tools/build_fpk.py 0.1.0 --platform x86   # 只产 x86
    python3 tools/build_fpk.py 0.1.0 --platform arm   # 只产 arm

包结构：
    顶层      app.tgz  cmd/  config/  ICON.PNG  ICON_256.PNG  manifest
    app.tgz   ouying/  ui/  config/
    manifest  platform = x86|arm；checksum = app.tgz 的 md5

约定：
    - app.tgz 与 x86/arm 完全相同（纯 Python 标准库 + shell，无原生二进制）。
    - 只有 manifest 的 platform 行不同；一份载荷，两个包。
    - 包内不得出现 .so / .node / __pycache__ / Cookie / data/ / screenshots。
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys
import tarfile
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
APP = os.path.join(ROOT, "src", "ouying")
APP_DIR = os.path.join(APP, "app")

APP_ITEMS = ["ouying", "ui"]
APP_EXTRA = [os.path.join(APP, "config")]
FPK_ITEMS = ["app.tgz", "cmd", "config", "ICON.PNG", "ICON_256.PNG", "manifest"]
PLATFORMS = ("x86", "arm")

BAD_SUFFIXES = (".pyc", ".so", ".dll", ".dylib", ".node", ".exe")
BAD_NAMES = {"__pycache__", "data", "screenshots", "cookies.json",
             "storage_state.json", "quark_state.json"}


def normalize_platform(value: str) -> str:
    p = (value or "").strip().lower()
    if p not in PLATFORMS + ("all",):
        raise ValueError("platform 只能是 %s 或 all，收到 %r" % (", ".join(PLATFORMS), value))
    return p


def output_name(version: str, platform: str, ext: str = ".fpk") -> str:
    return "ouying-%s-%s%s" % (version, normalize_platform(platform), ext)


def render_manifest(text: str, version: str, platform: str, checksum: str) -> str:
    platform = normalize_platform(platform)
    man = re.sub(r"(?m)^version\s*=.*$", "version               = %s" % version, text)
    man = re.sub(r"(?m)^platform\s*=.*$", "platform              = %s" % platform, man)
    man = re.sub(r"(?m)^checksum\s*=.*\n?", "", man)
    if not man.endswith("\n"):
        man += "\n"
    return man + "checksum              = %s\n" % checksum


def gate(src: str) -> None:
    """硬门禁：拒绝任何架构相关二进制、登录态和运行数据。"""
    for root, dirs, files in os.walk(src):
        for name in list(dirs) + files:
            if name in BAD_NAMES:
                raise SystemExit("拒绝打包：发现 %s（%s）" % (name, root))
            if name.endswith(BAD_SUFFIXES):
                raise SystemExit("拒绝打包：发现二进制/缓存 %s（%s）" % (name, root))
            if name.endswith("_state.json") or name == "cookies.json":
                raise SystemExit("拒绝打包：发现登录态 %s（%s）" % (name, root))


def excluded(name: str) -> bool:
    base = os.path.basename(name)
    return (base in BAD_NAMES or base.endswith(".pyc") or base.endswith(".log")
            or base.endswith(".bak") or base.endswith(".tmp"))


def is_exec(path: str) -> bool:
    if path.endswith(".sh"):
        return True
    return os.sep + "cmd" + os.sep in path + os.sep


def add_tree(tf: tarfile.TarFile, path: str, arcname: str) -> None:
    if excluded(path):
        return
    ti = tf.gettarinfo(path, arcname=arcname)
    if ti.isdir():
        ti.name = ti.name.rstrip("/")
        ti.mode = 0o755
        tf.addfile(ti)
        for child in sorted(os.listdir(path)):
            add_tree(tf, os.path.join(path, child), arcname + "/" + child)
    else:
        ti.mode = 0o755 if is_exec(path) else 0o644
        with open(path, "rb") as fh:
            tf.addfile(ti, fh)


def build_app_tgz(out_app: str) -> str:
    if os.path.exists(out_app):
        os.unlink(out_app)
    with tarfile.open(out_app, "w:gz", format=tarfile.GNU_FORMAT) as tf:
        for item in APP_ITEMS:
            add_tree(tf, os.path.join(APP_DIR, item), item)
        for path in APP_EXTRA:
            add_tree(tf, path, os.path.basename(path))
    with open(out_app, "rb") as fh:
        return hashlib.md5(fh.read()).hexdigest()


def build_fpk(out_fpk: str, out_app: str, out_manifest: str) -> str:
    if os.path.exists(out_fpk):
        os.unlink(out_fpk)
    with tarfile.open(out_fpk, "w:gz", format=tarfile.GNU_FORMAT) as tf:
        for item in FPK_ITEMS:
            p = os.path.join(APP, item)
            if item == "app.tgz":
                p = out_app
            elif item == "manifest":
                p = out_manifest
            add_tree(tf, p, item)
    h = hashlib.sha256()
    with open(out_fpk, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description="打包偶影 FPK（x86 / arm）")
    ap.add_argument("version")
    ap.add_argument("--platform", default="all", help="x86 / arm / all（默认 all）")
    ns = ap.parse_args()

    ver = ns.version
    platforms = list(PLATFORMS) if ns.platform == "all" else [normalize_platform(ns.platform)]

    gate(os.path.join(APP_DIR, "ouying"))
    gate(os.path.join(APP_DIR, "ui"))
    gate(os.path.join(APP, "config"))

    out_dir = os.path.join(ROOT, "dist")
    os.makedirs(out_dir, exist_ok=True)
    out_app = os.path.join(APP, "app.tgz")

    print("### 1) 打包 app.tgz（多架构共用）")
    ck = build_app_tgz(out_app)
    print("    app.tgz = %d 字节  md5 = %s" % (os.path.getsize(out_app), ck))

    with open(os.path.join(APP, "manifest"), encoding="utf-8") as fh:
        man_text = fh.read()

    tmpdir = tempfile.mkdtemp(prefix="ouying-fpk-")
    for plat in platforms:
        out_fpk = os.path.join(out_dir, output_name(ver, plat))
        out_manifest = os.path.join(tmpdir, "manifest-%s" % plat)
        with open(out_manifest, "w", encoding="utf-8") as fh:
            fh.write(render_manifest(man_text, ver, plat, ck))
        print("### 2) 打包 fpk [%s]" % plat)
        sha = build_fpk(out_fpk, out_app, out_manifest)
        with open(out_fpk + ".sha256", "w", encoding="utf-8") as fh:
            fh.write("%s  %s\n" % (sha, os.path.basename(out_fpk)))
        print("    %s  %d 字节" % (out_fpk, os.path.getsize(out_fpk)))
        print("    sha256 %s" % sha)
    return 0


if __name__ == "__main__":
    sys.exit(main())
