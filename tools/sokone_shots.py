#!/usr/bin/env python3
"""底値メモの撮影画像と共通の文言から、日英の取扱説明の前段を更新する"""
import json
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

SITE = Path(__file__).resolve().parents[1]
APP = SITE.parent / "Sokone"
SOURCE = APP / "fastlane/screenshots/ja"
CONFIG = json.loads((APP / "Scripts/StoreScreenshots/showcase.json").read_text())
DEVICE = CONFIG["devices"][0]
SCENES = CONFIG["scenes"]
# 日本のApp Storeだけで配信しているため、英語版も同じリンクを使う
STORE_URL = "https://apps.apple.com/jp/app/id6844071227"

EXTRAS = [
    ("🏷️", "タグで分類", "商品に複数のタグを付けて<wbr>絞り込めます", "Tags", "Filter products using multiple tags"),
    ("🧮", "値引きと消費税", "店頭表示から<wbr>税込価格を計算", "Discounts and tax", "Calculate the tax-inclusive price"),
    ("⚖️", "容量で比較", "容量を入れると<wbr>1gあたりの金額も表示", "Compare by size", "Enter the package size to see the price per gram or per item"),
    ("📍", "店舗の自動選択", "位置情報の許可があれば<wbr>保存履歴から候補を選択", "Store suggestions", "Use saved history when location access is allowed"),
    ("🌙", "ダークモード", "設定でライト・ダーク・自動を<wbr>選べて、夜も目にやさしい", "Dark Mode", "Choose Light, Dark or Automatic in Settings for comfortable viewing at night"),
    ("📦", "バックアップ", "記録を書き出して<wbr>別の端末でも読み込めます。<wbr>プレミアムではiCloud Driveに自動保存", "Backup", "Export and restore your records. Premium adds automatic backups to iCloud Drive"),
]


def write_webp(image, path):
    with tempfile.NamedTemporaryFile(suffix=".png") as temp:
        image.save(temp.name)
        subprocess.run(["cwebp", "-quiet", "-q", "82", "-resize", "640", "0", temp.name, "-o", str(path)], check=True)
    path.chmod(0o644)
    with Image.open(path) as output:
        return output.size


def image_element(filename, size, alt, *, lazy=True):
    loading = ' loading="lazy"' if lazy else ''
    return f'<img src="images/{filename}" width="{size[0]}" height="{size[1]}" alt="{alt}"{loading}>'


def update_page(folder, lang):
    english = lang == "en"
    image_sizes = {}
    panel_sizes = {}
    for index, scene in enumerate(SCENES):
        with Image.open(SOURCE / f'{DEVICE["name"]}-{scene["source"]}.png') as photo:
            photo = photo.convert("RGB")
            slug = scene["slug"]
            image_sizes[slug] = write_webp(photo, folder / "images" / f"showcase-{slug}.webp")
            if index:
                bounds = DEVICE["history" if index == 1 else "buyTime"][0]
                box = tuple(round(value * dimension) for value, dimension in zip(bounds, photo.size * 2))
                panel_sizes[slug] = write_webp(photo.crop(box), folder / "images" / f"showcase-{slug}-panel.webp")

    hero_title = "Is today a good time to buy?" if english else "今日は<wbr>買いどき？"
    hero_intro = ("See what you paid last time.<br>Compare today’s shelf price with your own shopping history."
                  if english else "前はいくらで買った？<br>いつもの買い物履歴で、今日の店頭価格を見比べる")
    action = "View on the App Store (Japan)" if english else "App Store で見る"
    heading = "What you can do on each screen" if english else "画面ごとにできること"
    title = "Sokone User Guide" if english else "底値メモの取扱説明"
    stage = []
    for position, scene in zip(("left", "center", "right"), SCENES):
        slug = scene["slug"]
        shot = image_element(f"showcase-{slug}.webp", image_sizes[slug], "", lazy=position != "center")
        stage.append(f'      <div class="pop-phone pop-phone-{position}">{shot}</div>')
    stage_html = "\n".join(stage)
    front = [f'''  <!-- pop-front:begin -->
  <section class="pop-hero">
    <div class="pop-hero-title">
      <img class="pop-hero-icon" src="../../../images/icon-sokone.png" width="48" height="48" alt="">
      <h1>{title}</h1>
    </div>
    <p class="pop-catch">{hero_title}</p>
    <p class="pop-sub">{hero_intro}</p>
    <a class="pop-store" href="{STORE_URL}">{action}</a>
    <div class="pop-stage" aria-hidden="true">
      <div class="sokone-price-band"></div>
      <div class="sokone-price-line"></div>
{stage_html}
    </div>
  </section>
  <section class="pop-section">
    <h2>{heading}</h2>
    <div class="pop-scenes">''']
    for index, scene in enumerate(SCENES):
        slug = scene["slug"]
        copy = scene[lang]
        size = panel_sizes[slug] if index else image_sizes[slug]
        asset = f"showcase-{slug}{'-panel' if index else ''}.webp"
        view_class = "pop-panel" if index else "pop-phone"
        front.append(f'''      <article class="pop-scene pop-scene-{slug}" style="--tone: {scene["tone"]}">
        <div class="pop-scene-text">
          <span class="pop-tab">{copy["tab"]}</span>
          <h3>{copy["title"]}</h3>
          <p>{copy["text"]}</p>
        </div>
        <div class="pop-scene-view"><div class="{view_class}">{image_element(asset, size, copy['tab'])}</div></div>
      </article>''')
    more = "More ways to use Sokone" if english else "こんなこともできます"
    front.append(f'''    </div>
  </section>
  <section class="pop-section">
    <h2>{more}</h2>
    <div class="pop-more">''')
    for emoji, ja_title, ja_text, en_title, en_text in EXTRAS:
        label, text = (en_title, en_text) if english else (ja_title, ja_text)
        front.append(f'      <div class="pop-more-item"><span class="pop-emoji" aria-hidden="true">{emoji}</span><strong>{label}</strong><small>{text}</small></div>')
    front.append('    </div>\n  </section>\n  <!-- pop-front:end -->')
    path = folder / "sokone.html"
    source = path.read_text()
    rendered = "\n".join(front)
    if "<!-- pop-front:begin -->" in source:
        source = re.sub(r"  <!-- pop-front:begin -->.*?<!-- pop-front:end -->", lambda _: rendered, source, count=1, flags=re.S)
    else:
        source, count = re.subn(r'  <section class="pop-hero">.*?</section>', lambda _: rendered, source, count=1, flags=re.S)
        assert count == 1
        start = '  <section class="section" id="guide" aria-labelledby="guide-heading">'
        parts = "16 tips" if english else "16項目"
        summary = "Open the illustrated guide" if english else "図解で詳しい使い方を見る"
        guide = f'  <details class="pop-all" id="guide">\n    <summary>{summary}<span class="pop-count">{parts}</span></summary>\n  <section class="section" aria-labelledby="guide-heading">'
        assert start in source
        source = source.replace(start, guide, 1).replace("</main>", "  </details>\n</main>", 1)
    path.write_text(source)


for directory, language in (("jp", "ja"), ("en", "en")):
    update_page(SITE / "docs" / directory / "sumpo/Sokone", language)
