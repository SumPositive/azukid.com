#!/usr/bin/env python3
"""和暦年齢メモ（Nenrin）の fastlane スクリーンショットを、取扱説明用の WebP に変換する

使い方: python3 tools/nenrin_shots.py [AgeMemo リポジトリのフォルダ]
必要なもの: Pillow、cwebp（brew install webp）
言葉は tools/nenrin_front.py
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

REPO = Path(sys.argv[1] if 1 < len(sys.argv) else "/Volumes/usb256/GitWork/AgeMemo")
SRC = REPO / "fastlane/screenshots"
DOCS = Path(__file__).resolve().parent.parent / "docs"
DEVICE = "iPhone 17 Pro Max"
# fastlane の言語フォルダ → サイトの言語フォルダ
LOCALES = {"ja": "jp", "en-US": "en"}
# 画面全体を使う写真（切り抜きはなし）
SCREENS = {"01YearList": "birthyear", "02Personal": "myself",
           "03YearDetail": "yeardetail", "04Roster": "roster"}


def save(im, dst, width, quality=82):
    with tempfile.NamedTemporaryFile(suffix=".png") as tmp:
        im.save(tmp.name)
        subprocess.run(["cwebp", "-quiet", "-q", str(quality), "-resize", str(width), "0",
                        tmp.name, "-o", str(dst)], check=True)
    dst.chmod(0o644)


def sheet(im):
    """名簿シートを切り抜く（compose.swift の writeSheet と同じ探し方）。外側は透明にする"""
    im = im.convert("RGB")
    w, h = im.size
    px = im.load()
    cx = w // 2

    def is_sheet(c):
        return all(abs(a - b) < 6 for a, b in zip(c, (242, 242, 247)))

    def bright(c):
        return min(c) > 225

    top = next(y for y in range(h // 10, h) if is_sheet(px[cx, y]))
    last_white = next(y for y in range(h - 1, top, -1) if min(px[cx, y]) > 251)
    left, right = cx, cx
    for y in range(top, last_white, 4):
        if not bright(px[cx, y]):
            continue
        left = min(left, next((x + 1 for x in range(cx - 1, -1, -1) if not bright(px[x, y])), 0))
        right = max(right, next((x for x in range(cx, w) if not bright(px[x, y])), w))
    bottom = min(h, last_white + (right - left) // 25)
    out = Image.new("RGBA", (right - left, bottom - top), (0, 0, 0, 0))
    op = out.load()
    for y in range(top, bottom):
        xs = [x for x in range(left, right) if bright(px[x, y])]
        if not xs:
            continue
        for x in range(xs[0], xs[-1] + 1):
            op[x - left, y - top] = px[x, y] + (255,)
    return out


missing = []
for src_loc, dst_loc in LOCALES.items():
    out = DOCS / dst_loc / "sumpo/Nenrin/images"
    out.mkdir(parents=True, exist_ok=True)
    for shot, name in SCREENS.items():
        src = SRC / src_loc / f"{DEVICE}-{shot}.png"
        if not src.exists():
            missing.append(src)
            continue
        im = Image.open(src).convert("RGB")
        save(im, out / f"{name}.webp", 640)
        print(dst_loc, name, im.size)
        if name == "roster":
            # 名簿シートは画面の下半分にあり、カードでは隠れるので切り抜いて重ねる
            cut = sheet(im)
            save(cut, out / "roster-sheet.webp", 600)
            print(dst_loc, "roster-sheet", cut.size, "→ 600x", round(600 * cut.size[1] / cut.size[0]))

if missing:
    print("\n注意: 撮影されていない画面があります。fastlane screenshots のあとで再実行してください")
    for m in missing:
        print("  ", m)
    sys.exit(1)
