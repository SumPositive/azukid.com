#!/usr/bin/env python3
"""和暦年齢メモ（Nenrin）の取扱説明の前段を、ja/en のページへ差し込む

言葉の表はこのファイルだけにある。App Store の合成画像（AgeMemo リポジトリの
Scripts/StoreScreenshots/compose.swift）の copies も、ここから書き出して食い違わないようにする

使い方:
  python3 tools/nenrin_front.py                            # ja/en のページの前段を差し替える
  python3 tools/nenrin_front.py --swift <compose.swift>    # compose.swift の copies を差し替える
画像は tools/nenrin_shots.py で作る

初回は従来の page-header を前段に置き換え、「機能」の一覧を前段の
<details class="pop-all"> へ移す。2回目以降は前段の中の一覧をそのまま持ち越す
"""
import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
APP_ID = "6805710017"

# 場面の並び（App Store の並びと同じ）。画像名・地の色・落款の漢数字
# 色は小豆・藍・松葉・江戸紫。compose.swift の Scene.tone と同じにする
SCENES = [
    {"img": "birthyear", "tone": "#9c4842", "seal": "壱"},
    {"img": "myself", "tone": "#2f4f74", "seal": "弐"},
    {"img": "yeardetail", "tone": "#3f5f3a", "seal": "参"},
    {"img": "roster", "tone": "#5b4476", "seal": "肆", "sheet": True},
]

# サイトの言語フォルダ → (fastlane の言語フォルダ, App Store の国)
LOCALES = {"jp": ("ja", "jp"), "en": ("en-US", "us")}

# 折り返してよい位置は <wbr>
T = {
    "jp": {
        "h1": "和暦年齢メモ　取扱説明",
        "catch": "和暦・年齢・干支を<wbr>1行で引く",
        "sub": "西暦・和暦・年齢・干支をまとめた早見表です<br>年ごとのメモと、家族の誕生日や記念日も",
        "store": "App Store で見る",
        "h2": "画面ごとにできること",
        "more": "こんなこともできます",
        "all": "すべての機能を見る",
        "features": "機能",
        "scenes": [
            ("生まれ年", "年齢から<wbr>生まれ年が<wbr>すぐ分かる",
             "西暦・和暦・年齢を1行に。<wbr>「昭和47年生まれは<wbr>今何歳？」も<wbr>「48歳は<wbr>何年生まれ？」も<wbr>同じ一覧で引けます"),
            ("自分", "干支も厄年も<wbr>長寿祝いも",
             "生年月日を入れると、<wbr>その年の自分の年齢に<wbr>干支・九星・厄年・還暦などの<wbr>節目を添えます"),
            ("年の詳細", "その年の<wbr>六曜と月齢",
             "行をタップすると<wbr>その年のカレンダー。<wbr>大安や満月が<wbr>ひと目で分かり、<wbr>年ごとに<wbr>メモも残せます"),
            ("名簿", "家族の誕生日と<wbr>記念日も",
             "名簿から選ぶと、<wbr>その人の年齢や<wbr>結婚記念日の<wbr>何周年かを<wbr>一覧に表示します"),
        ],
        "alts": ["生まれ年の一覧。西暦・和暦・年齢が1行に並ぶ",
                 "自分の一覧。年齢に干支・九星と、厄年・還暦などの節目が並ぶ",
                 "1963年の詳細。干支・九星とメモ欄、六曜と月の満ち欠けのカレンダー",
                 "名簿のシート。家族の誕生日と結婚記念日"],
        "items": [
            ("🏯", "江戸期からの元号", "慶長・元禄も<wbr>正しく表示"),
            ("🧭", "どこからでも移動", "年齢・西暦・元号年で。<wbr>昭和100年も換算"),
            ("🎎", "満年齢と数え年", "長寿祝い・厄年も<wbr>数え方に合わせて"),
            ("👪", "比較一覧", "家族の年齢を<wbr>横に並べて"),
            ("🌏", "英語表示", "暦は日本語のまま、<wbr>読みと解説付き"),
            ("💾", "バックアップ", "ファイルへ。<wbr>プレミアムは<wbr>iCloudへ自動で"),
        ],
    },
    "en": {
        "h1": "Nenrin User Guide",
        "catch": "Japanese years at a glance",
        "sub": "Western year, era, age and zodiac on one line.<br>Notes for every year, plus family birthdays and anniversaries.",
        "store": "View on the App Store",
        "h2": "What each screen does",
        "more": "And there’s more",
        "all": "See all features",
        "features": "Features",
        "scenes": [
            ("Birth year", "From age to birth year",
             "Western year, Japanese era and age on one line. “How old is someone born in 昭和47?” and “When was a 48-year-old born?” come from the same list."),
            ("Myself", "Zodiac and milestone years",
             "Enter your birth date to see your age in every year, with the zodiac, nine star, 厄年 unlucky years and 還暦-style longevity celebrations."),
            ("Year detail", "Rokuyo and moon, year by year",
             "Tap a row to open that year’s calendar. Lucky 大安 days and full moons stand out, and you can keep a note for each year."),
            ("Roster", "Family birthdays and anniversaries",
             "Pick someone from the roster to see their age each year — or, for a wedding anniversary, which year it marks."),
        ],
        "alts": ["Birth year list with the Western year, Japanese era and age on one line",
                 "Myself list with ages, zodiac, nine star and milestones such as 厄年 and 還暦",
                 "Detail for 1963 with zodiac, nine star, a note field and a calendar of rokuyo and moon phases",
                 "Roster sheet with family birthdays and a wedding anniversary"],
        "items": [
            ("🏯", "Eras back to the Edo period", "慶長, 元禄 and more"),
            ("🧭", "Jump any way", "By age, Western year or era — even 昭和100"),
            ("🎎", "Actual or traditional age", "Celebrations and 厄年 follow your choice"),
            ("👪", "Compare Ages", "Family ages side by side"),
            ("🌏", "Made for English", "Calendar terms stay Japanese, with readings"),
            ("💾", "Back up & restore", "To a file, or to iCloud with Premium"),
        ],
    },
}

# 名簿シートの切り抜き（tools/nenrin_shots.py が書き出す roster-sheet.webp）の高さ。幅は600
SHEET_HEIGHT = 0

BEGIN = "<!-- pop-front:begin -->"
END = "<!-- pop-front:end -->"
GRID = re.compile(r'<div class="feature-grid">\n.*?\n\s*</div>', re.S)


def front(site: str, grid: str) -> str:
    t = T[site]
    country = LOCALES[site][1]
    img = [s["img"] for s in SCENES]
    alts = t["alts"]

    def phone(i, cls="", lazy=False):
        c = f"pop-phone{(' ' + cls) if cls else ''}"
        attr = ' loading="lazy"' if lazy else ""
        return (f'<div class="{c}"><img src="images/{img[i]}.webp" width="640" height="1391" '
                f'alt="{alts[i]}"{attr}></div>')

    def sheet(i):
        # 名簿シートは画面の下半分にあるので、切り抜いて端末の手前に重ねる
        return (f'<div class="pop-panel pop-sheet"><img src="images/{img[i]}-sheet.webp" width="600" '
                f'height="{SHEET_HEIGHT}" alt="" loading="lazy"></div>')

    scenes = []
    for i, (s, (tab, title, text)) in enumerate(zip(SCENES, t["scenes"])):
        scenes.append(f"""      <div class="pop-scene" style="--tone: {s['tone']}">
        <div class="pop-scene-text">
          <div class="pop-meta"><span class="pop-seal" aria-hidden="true">{s['seal']}</span><span class="pop-tab">{tab}</span></div>
          <h3>{title}</h3>
          <p>{text}</p>
        </div>
        <div class="pop-scene-view">{phone(i, lazy=True)}{sheet(i) if s.get('sheet') else ''}</div>
      </div>""")
    items = "\n".join(
        f'      <div class="pop-more-item"><span class="pop-emoji" aria-hidden="true">{e}</span>'
        f'<strong>{a}</strong><small>{b}</small></div>' for e, a, b in t["items"])
    count = grid.count('class="feature-item"')
    scene_html = "\n".join(scenes)
    return f"""{BEGIN}
  <!-- 前段：画面写真でひと目で伝える。言葉は tools/nenrin_front.py、画像は tools/nenrin_shots.py で作る -->
  <section class="pop-hero">
    <div class="pop-hero-text">
      <div class="pop-hero-title">
        <img class="pop-hero-icon" src="../../../images/icon-nenrin.png" alt="">
        <h1>{t['h1']}</h1>
      </div>
      <p class="pop-catch">{t['catch']}</p>
      <p class="pop-sub">{t['sub']}</p>
      <a class="pop-store" href="https://apps.apple.com/{country}/app/id{APP_ID}">{t['store']}</a>
    </div>
    <div class="pop-stage">
      <div class="pop-rings" aria-hidden="true"><i></i><i></i><i></i></div>
      {phone(0, 'pop-phone-left')}
      {phone(2, 'pop-phone-right')}
      {phone(1, 'pop-phone-center')}
    </div>
  </section>

  <section class="pop-section">
    <h2>{t['h2']}</h2>
    <div class="pop-scenes">
{scene_html}
    </div>
  </section>

  <section class="pop-section">
    <h2>{t['more']}</h2>
    <div class="pop-more">
{items}
    </div>
    <details class="pop-all">
      <summary>{t['all']}<span class="pop-count">{count}</span></summary>
    {grid}
    </details>
  </section>
  {END}"""


def sheet_height(site):
    """切り抜いたシートの実際の高さ（幅600）"""
    from PIL import Image
    path = DOCS / site / "sumpo/Nenrin/images/roster-sheet.webp"
    if not path.exists():
        sys.exit(f"{path} がありません。先に python3 tools/nenrin_shots.py を実行してください")
    return Image.open(path).size[1]


def update_pages():
    global SHEET_HEIGHT
    for site in LOCALES:
        SHEET_HEIGHT = sheet_height(site)
        path = DOCS / site / "sumpo/Nenrin/nenrin.html"
        html = path.read_text(encoding="utf-8")
        if BEGIN in html:
            grid = GRID.search(html[html.index(BEGIN):html.index(END)]).group(0)
            html = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END), lambda _: front(site, grid), html,
                          flags=re.S)
        else:
            # 初回: 「機能」の節から一覧を取り出して節を消し、page-header を前段に置き換える
            section = re.compile(r'  <section class="content-section">\n    <h2>' + re.escape(T[site]["features"])
                                 + r'</h2>\n.*?</section>\n\n?', re.S)
            m = section.search(html)
            if not m:
                sys.exit(f"「{T[site]['features']}」の節が見つかりません: {path}")
            grid = GRID.search(m.group(0)).group(0)
            html = html[:m.start()] + html[m.end():]
            html, n = re.subn(r'  <div class="page-header">.*?\n  </div>\n', lambda _: "  " + front(site, grid) + "\n",
                              html, count=1, flags=re.S)
            if n != 1:
                sys.exit(f"page-header が見つかりません: {path}")
        html = html.replace('<main class="page">', '<main class="page pop-nenrin">')
        path.write_text(html, encoding="utf-8")
        print("更新:", path.relative_to(DOCS))


def swift_string(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def update_swift(path: Path):
    lines = ["let copies: [String: [Copy]] = ["]
    for site, (lang, _) in LOCALES.items():
        lines.append(f'    "{lang}": [')
        for tab, title, text in T[site]["scenes"]:
            lines.append(f'        Copy(tab: "{swift_string(tab)}", title: "{swift_string(title)}", '
                         f'text: "{swift_string(text)}"),')
        lines.append("    ],")
    lines.append("]")
    src = path.read_text(encoding="utf-8")
    begin, end = "// BEGIN copies", "// END copies"
    head, rest = src.split(begin, 1)
    _, tail = rest.split(end, 1)
    note = "（azukid.com の tools/nenrin_front.py --swift で書き出す。手で直さない）\n"
    path.write_text(head + begin + note + "\n".join(lines) + "\n" + end + tail, encoding="utf-8")
    print("更新:", path)


if __name__ == "__main__":
    if "--swift" in sys.argv:
        update_swift(Path(sys.argv[sys.argv.index("--swift") + 1]))
    else:
        update_pages()
