#!/usr/bin/env python3
"""割勘（DialSplit / Divigo）の fastlane スクリーンショットを、取扱説明用の WebP に変換する

使い方: python3 tools/dialsplit_shots.py [DialSplit リポジトリのフォルダ]
必要なもの: Pillow、cwebp（brew install webp）
あわせて、前段の背景に使う革の画像（アプリの背景と同じもの）を docs/images へ書き出す
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageOps

REPO = Path(sys.argv[1] if 1 < len(sys.argv) else "/Volumes/usb256/GitWork/DialSplit")
SRC = REPO / "fastlane/screenshots"
ASSETS = REPO / "DialSplit/Resources/Assets.xcassets"
DOCS = Path(__file__).resolve().parent.parent / "docs"
DEVICE = "iPhone 17 Pro Max"
# fastlane の言語フォルダ → サイトの言語フォルダ
LOCALES = {"ja": "jp", "en-US": "en", "de-DE": "de", "es-ES": "es", "fr-FR": "fr",
           "it": "it", "ko": "ko", "zh-Hant": "zh-Hant"}
# 画面全体を使う写真（切り抜きはなし）
SCREENS = {"01MainScreen": "main", "02Settings": "settings", "03PanelStyle": "style"}


def save(im, dst, width, quality=82):
    with tempfile.NamedTemporaryFile(suffix=".png") as tmp:
        im.save(tmp.name)
        subprocess.run(["cwebp", "-quiet", "-q", str(quality), "-resize", str(width), "0",
                        tmp.name, "-o", str(dst)], check=True)
    dst.chmod(0o644)


def leather_tile(name):
    """革の画像を上下左右に鏡写しで4枚並べ、継ぎ目の出ない敷き詰め用にする"""
    src = next((ASSETS / f"leather_{name}.imageset").glob("*.png"))
    im = Image.open(src).convert("RGB")
    w, h = im.size
    tile = Image.new("RGB", (w * 2, h * 2))
    tile.paste(im, (0, 0))
    tile.paste(ImageOps.mirror(im), (w, 0))
    tile.paste(ImageOps.flip(im), (0, h))
    tile.paste(ImageOps.flip(ImageOps.mirror(im)), (w, h))
    dst = DOCS / f"images/dialsplit-leather-{name}.webp"
    save(tile, dst, w, quality=70)   # 半分の大きさで十分（暗く重ねるため）
    print("革:", dst.relative_to(DOCS), tile.size)


for name in ("brown", "black"):
    leather_tile(name)

for src_loc, dst_loc in LOCALES.items():
    out = DOCS / dst_loc / "sumpo/DialSplit/images"
    out.mkdir(parents=True, exist_ok=True)
    for shot, name in SCREENS.items():
        im = Image.open(SRC / src_loc / f"{DEVICE}-{shot}.png").convert("RGB")
        save(im, out / f"{name}.webp", 640)
        print(dst_loc, name, im.size)
