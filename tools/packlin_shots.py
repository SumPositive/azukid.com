#!/usr/bin/env python3
"""モチメモの fastlane スクリーンショットを、取扱説明用の WebP に変換する

使い方: python3 tools/packlin_shots.py [スクリーンショットのフォルダ]
必要なもの: Pillow、cwebp（brew install webp）
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

SRC = Path(sys.argv[1] if 1 < len(sys.argv)
           else "/Volumes/usb256/GitWork/Packlin/fastlane/screenshots")
DOCS = Path(__file__).resolve().parent.parent / "docs"
DEVICE = "iPhone 17 Pro Max"
# fastlane の言語フォルダ → サイトの言語フォルダ
LOCALES = {"ja": "jp", "en-US": "en", "de-DE": "de", "es-ES": "es",
           "fr-FR": "fr", "it": "it", "ko": "ko", "zh-Hant": "zh-Hant"}
# 画面全体を使う写真
SCREENS = {"01PackList": "packs", "02ItemBrowse": "tags",
           "05PublicGallery": "gallery", "06AIRequest": "ai"}
# 数量の吹き出しだけを切り抜く写真
BUBBLES = {"03QuantityPanel": "quantity"}


def cream(p):
    """吹き出しのクリーム色か"""
    r, g, b = p
    return 240 <= r and b <= 236 and 12 <= r - b and 5 <= g - b


def bubble_box(im):
    """横いっぱいにクリーム色が続く行を吹き出しの本体とみなし、その範囲を返す（上の小さな三角は除く）"""
    step = 4   # 間引いて数える
    w, h = im.size
    px = im.load()
    rows = {y: sum(cream(px[x, y]) for x in range(0, w, step)) for y in range(0, h, step)}
    most = max(rows.values())
    ys = [y for y, n in rows.items() if most / 2 <= n and 0 < n]
    top, bottom = ys[0], ys[-1] + step
    cols = {x: sum(cream(px[x, y]) for y in range(top, bottom, step)) for x in range(0, w, step)}
    col_most = max(cols.values())
    xs = [x for x, n in cols.items() if col_most * 0.3 <= n and 0 < n]
    return xs[0], top, xs[-1] + step, bottom


def save(im, dst, width):
    with tempfile.NamedTemporaryFile(suffix=".png") as tmp:
        im.save(tmp.name)
        subprocess.run(["cwebp", "-quiet", "-q", "82", "-resize", str(width), "0",
                        tmp.name, "-o", str(dst)], check=True)
    dst.chmod(0o644)


for src_loc, dst_loc in LOCALES.items():
    out = DOCS / dst_loc / "sumpo/Packlin/images"
    out.mkdir(parents=True, exist_ok=True)
    for shot, name in SCREENS.items():
        save(Image.open(SRC / src_loc / f"{DEVICE}-{shot}.png").convert("RGB"),
             out / f"{name}.webp", 640)
    for shot, name in BUBBLES.items():
        im = Image.open(SRC / src_loc / f"{DEVICE}-{shot}.png").convert("RGB")
        box = bubble_box(im)
        print(dst_loc, name, box)
        save(im.crop(box), out / f"{name}.webp", 640)
