#!/usr/bin/env python3
"""クレメモ（Deferin）の fastlane スクリーンショットを、取扱説明用の WebP に変換する

使い方: python3 tools/creditmemo_shots.py [スクリーンショットのフォルダ]
必要なもの: Pillow、cwebp（brew install webp）
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

SRC = Path(sys.argv[1] if 1 < len(sys.argv)
           else "/Volumes/usb256/GitWork/CreditMemo/fastlane/screenshots")
DOCS = Path(__file__).resolve().parent.parent / "docs"
DEVICE = "iPhone 17 Pro Max"
# fastlane の言語フォルダ → サイトの言語フォルダ
LOCALES = {"ja": "jp", "en-US": "en", "de-DE": "de", "ko": "ko", "zh-Hant": "zh-Hant"}
# 画面全体を使う写真（切り抜きはなし）
SCREENS = {"03PaymentStatus": "status", "02NewPayment": "new",
           "01MainScreen": "menu", "04PayMethods": "methods"}


def save(im, dst, width):
    with tempfile.NamedTemporaryFile(suffix=".png") as tmp:
        im.save(tmp.name)
        subprocess.run(["cwebp", "-quiet", "-q", "82", "-resize", str(width), "0",
                        tmp.name, "-o", str(dst)], check=True)
    dst.chmod(0o644)


for src_loc, dst_loc in LOCALES.items():
    out = DOCS / dst_loc / "sumpo/CreditMemo/images"
    out.mkdir(parents=True, exist_ok=True)
    for shot, name in SCREENS.items():
        im = Image.open(SRC / src_loc / f"{DEVICE}-{shot}.png").convert("RGB")
        save(im, out / f"{name}.webp", 640)
        print(dst_loc, name, im.size)
