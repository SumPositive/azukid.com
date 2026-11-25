#!/usr/bin/env python3
"""体調メモの fastlane スクリーンショットを、取扱説明用の WebP に変換する

使い方: python3 tools/condition_shots.py [スクリーンショットのフォルダ]
必要なもの: Pillow、cwebp（brew install webp）
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

SRC = Path(sys.argv[1] if 1 < len(sys.argv)
           else "/Volumes/usb256/GitWork/Condition/fastlane/screenshots")
DOCS = Path(__file__).resolve().parent.parent / "docs"
DEVICE = "iPhone 17 Pro Max"
# fastlane の言語フォルダ → サイトの言語フォルダ
LOCALES = {"ja": "jp", "en-US": "en", "ko": "ko", "zh-Hant": "zh-Hant"}
# 画面全体を使う写真
SCREENS = {"01Records": "records", "02Graph": "trends", "04Symptoms": "symptoms"}
# 図表パネルだけを切り抜く写真（何番目のパネルか。-1 は最後）
PANELS = {"03Statistics": ("stats", 0), "05SymptomFactors": ("factors", -1)}


def panel_box(im, index):
    """白地の中のパネルを縦に探し、指定した順番のものの範囲を返す"""
    w, h = im.size
    x = int(w * 0.055)                    # パネルの左端のすぐ内側
    top, bottom = int(h * 0.21), int(h * 0.90)   # 期間切替とタブバーを除く
    if index == -1:
        top = int(h * 0.12)
    runs, start = [], None
    for y in range(top, bottom + 1):
        inside = y < bottom and min(im.getpixel((x, y))) < 250
        if inside and start is None:
            start = y
        elif not inside and start is not None:
            runs.append((start, y))
            start = None
    # ハンドルなど小さなものは除く
    runs = [r for r in runs if h * 0.08 < r[1] - r[0]]
    y0, y1 = runs[index]
    # 横の範囲は、パネルの中央の高さで白地との境目を探す
    ym = y0 + 40
    xs = [i for i in range(w) if min(im.getpixel((i, ym))) < 250]
    return xs[0], y0, xs[-1] + 1, y1


def save(im, dst, width):
    with tempfile.NamedTemporaryFile(suffix=".png") as tmp:
        im.save(tmp.name)
        subprocess.run(["cwebp", "-quiet", "-q", "82", "-resize", str(width), "0",
                        tmp.name, "-o", str(dst)], check=True)
    dst.chmod(0o644)


for src_loc, dst_loc in LOCALES.items():
    out = DOCS / dst_loc / "sumpo/Condition/images"
    out.mkdir(parents=True, exist_ok=True)
    for shot, name in SCREENS.items():
        save(Image.open(SRC / src_loc / f"{DEVICE}-{shot}.png").convert("RGB"),
             out / f"{name}.webp", 640)
    for shot, (name, index) in PANELS.items():
        im = Image.open(SRC / src_loc / f"{DEVICE}-{shot}.png").convert("RGB")
        box = panel_box(im, index)
        print(dst_loc, name, box)
        save(im.crop(box), out / f"{name}.webp", 640)
