#!/usr/bin/env python3
"""割勘（DialSplit / Divigo）の取扱説明の前段を、8言語のページへ差し込む

言葉の表はこのファイルだけにある。App Store の合成画像（DialSplit リポジトリの
Scripts/StoreScreenshots/compose.swift）の copies も、ここから書き出して食い違わないようにする

使い方:
  python3 tools/dialsplit_front.py                    # 8言語のページの前段を差し替える
  python3 tools/dialsplit_front.py --swift <compose.swift>   # compose.swift の copies を差し替える
画像は tools/dialsplit_shots.py で作る
"""
import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
APP_ID = "467941202"

# 場面の並び（App Store の並びと同じ）。画像名・端末の元カット・革の色
SCENES = [
    {"img": "main", "tone": "#7a4a26", "class": ""},
    {"img": "settings", "tone": "#2b2724", "class": " pop-scene-black"},
    {"img": "style", "tone": "#8a3a2a", "class": " pop-scene-oxblood"},
]

# サイトの言語フォルダ → (fastlane の言語フォルダ, App Store の国)
LOCALES = {
    "jp": ("ja", "jp"), "en": ("en-US", "us"), "de": ("de-DE", "de"), "es": ("es-ES", "es"),
    "fr": ("fr-FR", "fr"), "it": ("it", "it"), "ko": ("ko", "kr"), "zh-Hant": ("zh-Hant", "tw"),
}

# 折り返してよい位置は <wbr>。韓国語は離したくない語を &nbsp; でつなぐ。仏語のコロン前は &nbsp;
T = {
    "jp": {
        "h1": "割勘　取扱説明",
        "catch": "ダイアルを回して<wbr>割り勘",
        "sub": "合計と人数を入れれば、区分ごとの支払額がすぐ出ます<br>テーブルに置いて、みんなで確かめられます",
        "store": "App Store で見る",
        "h2": "画面ごとにできること",
        "more": "こんなこともできます",
        "scenes": [
            ("主画面", "回すだけで<wbr>割り勘", "合計を入れて<wbr>人数ダイアルを<wbr>回すだけ。<wbr>B/C/Dの金額を決めれば、<wbr>残りはAに<wbr>自動で割り当てます"),
            ("設定", "区分名は<wbr>プリセットから", "大富豪・社長・金・特上など。<wbr>文字サイズや<wbr>外観モードも<wbr>選べます"),
            ("パネルスタイル", "好みの<wbr>見た目に", "明るさ・文字の色・濃淡と<wbr>背景のレザーを<wbr>その場で<wbr>変えられます"),
        ],
        "alts": ["主画面。合計と、区分ごとの人数・金額のパネル、金額ダイアルのステップ",
                 "設定画面。区分名プリセットと区分名、ダイアル設定・外観モード・文字サイズ",
                 "パネルスタイルのシート。明るさ・文字の色・濃淡・背景"],
        "items": [
            ("🔒", "人数ロック・全ロック", "不意の変化を<wbr>防ぎます"),
            ("🧮", "テンキーで計算", "÷ × − + で<wbr>下準備"),
            ("👆", "長押しでステップ設定", "金額ダイアルの<wbr>増減幅を変更"),
            ("💱", "通貨に自動対応", "¥ $ € ₩ など<wbr>地域に合わせて"),
            ("🔠", "文字サイズ", "標準の<wbr>1.5倍・2倍まで"),
            ("🎛️", "ダイアル設定", "感度とスタイルを<wbr>調整"),
        ],
    },
    "en": {
        "h1": "Divigo User Guide",
        "catch": "Split the bill with a dial",
        "sub": "Enter the total and the headcount, and each tier’s share appears at once.<br>Set it on the table and check it together.",
        "store": "View on the App Store",
        "h2": "What each screen does",
        "more": "And there’s more",
        "scenes": [
            ("Main screen", "Just turn the dial", "Enter the total and turn the people dials. Set the amounts for B/C/D, and the rest goes to A automatically."),
            ("Settings", "Tier names from presets", "VIP, Exec, Gold, Premium and more. Pick the font size and appearance mode, too."),
            ("Panel Style", "Make it your own", "Change the brightness, text color, tone and leather background on the spot."),
        ],
        "alts": ["Main screen with the total, the people and amount of each tier, and the amount dial steps",
                 "Settings screen with tier name presets, tier names, dial settings, appearance mode and font size",
                 "Panel Style sheet with brightness, text color, tone and background"],
        "items": [
            ("🔒", "People & full lock", "Prevents accidental changes"),
            ("🧮", "Keypad with math", "Work it out with ÷ × − +"),
            ("👆", "Long-press for steps", "Change the amount dial increment"),
            ("💱", "Currency-aware", "¥ $ € ₩ to match your region"),
            ("🔠", "Font size", "Up to 1.5× and 2×"),
            ("🎛️", "Dial settings", "Tune sensitivity and style"),
        ],
    },
    "de": {
        "h1": "Divigo Bedienungsanleitung",
        "catch": "Rechnung teilen per Drehregler",
        "sub": "Gesamtbetrag und Personenzahl eingeben – schon steht der Anteil jeder Stufe fest.<br>Auf den Tisch legen und gemeinsam prüfen.",
        "store": "Im App Store ansehen",
        "h2": "Was jede Ansicht kann",
        "more": "Und noch mehr",
        "scenes": [
            ("Hauptbildschirm", "Einfach am Regler drehen", "Gesamtbetrag eingeben und die Personenregler drehen. Beträge für B/C/D festlegen – der Rest geht automatisch an A."),
            ("Einstellungen", "Stufennamen aus Vorlagen", "VIP, Chef, Gold, Premium und mehr. Auch Schriftgröße und Erscheinungsbild sind wählbar."),
            ("Panel-Stil", "Ganz nach deinem Geschmack", "Helligkeit, Textfarbe, Ton und Lederhintergrund direkt anpassen."),
        ],
        "alts": ["Hauptbildschirm mit Summe, Personen und Betrag je Stufe sowie den Schritten des Betragsreglers",
                 "Einstellungen mit Stufennamen-Vorlagen, Stufennamen, Reglereinstellungen, Erscheinungsbild und Schriftgröße",
                 "Panel-Stil mit Helligkeit, Textfarbe, Ton und Hintergrund"],
        "items": [
            ("🔒", "Personen- und Komplettsperre", "Schützt vor versehentlichen Änderungen"),
            ("🧮", "Ziffernblock mit Rechnen", "Vorrechnen mit ÷ × − +"),
            ("👆", "Schritte per langem Drücken", "Schrittweite des Betragsreglers ändern"),
            ("💱", "Passende Währung", "¥ $ € ₩ je nach Region"),
            ("🔠", "Schriftgröße", "Bis 1,5× und 2×"),
            ("🎛️", "Reglereinstellungen", "Empfindlichkeit und Stil anpassen"),
        ],
    },
    "es": {
        "h1": "Guía de usuario de Divigo",
        "catch": "Divide la cuenta con el dial",
        "sub": "Introduce el total y las personas, y verás al instante lo que paga cada grupo.<br>Déjalo sobre la mesa y revisadlo juntos.",
        "store": "Ver en App Store",
        "h2": "Qué hace cada pantalla",
        "more": "Y hay más",
        "scenes": [
            ("Pantalla principal", "Solo gira el dial", "Introduce el total y gira los diales de personas. Fija los importes de B/C/D y el resto se asigna solo a A."),
            ("Ajustes", "Nombres con preajustes", "VIP, Jefe, Oro, Premium y más. También el tamaño de fuente y el modo de apariencia."),
            ("Estilo del panel", "A tu gusto", "Cambia el brillo, el color del texto, el tono y el fondo de cuero al momento."),
        ],
        "alts": ["Pantalla principal con el total, las personas e importes de cada grupo y los pasos del dial de importe",
                 "Pantalla de ajustes con preajustes de nombres, nombres de grupo, ajustes del dial, modo de apariencia y tamaño de fuente",
                 "Hoja de estilo del panel con brillo, color del texto, tono y fondo"],
        "items": [
            ("🔒", "Bloqueo de personas y total", "Evita cambios accidentales"),
            ("🧮", "Teclado con operaciones", "Calcula con ÷ × − +"),
            ("👆", "Pulsación larga para el paso", "Cambia el incremento del dial"),
            ("💱", "Moneda automática", "¥ $ € ₩ según tu región"),
            ("🔠", "Tamaño de fuente", "Hasta 1,5× y 2×"),
            ("🎛️", "Ajustes del dial", "Sensibilidad y estilo"),
        ],
    },
    "fr": {
        "h1": "Guide d'utilisation Divigo",
        "catch": "Partagez l’addition au cadran",
        "sub": "Saisissez le total et le nombre de personnes&nbsp;: la part de chaque groupe s’affiche aussitôt.<br>Posez-le sur la table et vérifiez ensemble.",
        "store": "Voir sur l’App Store",
        "h2": "Ce que fait chaque écran",
        "more": "Et ce n’est pas tout",
        "scenes": [
            ("Écran principal", "Il suffit de tourner", "Saisissez le total et tournez les molettes des personnes. Fixez les montants de B/C/D, le reste revient automatiquement à A."),
            ("Réglages", "Des noms tout prêts", "VIP, PDG, Or, Premium et d’autres. Choisissez aussi la taille du texte et le mode d’apparence."),
            ("Style du panneau", "À votre goût", "Changez la luminosité, la couleur du texte, la teinte et le fond en cuir sur-le-champ."),
        ],
        "alts": ["Écran principal avec le total, les personnes et montants de chaque groupe et les pas de la molette des montants",
                 "Écran des réglages avec les préréglages de noms, les noms des groupes, les réglages du cadran, le mode d’apparence et la taille du texte",
                 "Feuille Style du panneau avec luminosité, couleur du texte, teinte et arrière-plan"],
        "items": [
            ("🔒", "Verrou des personnes et complet", "Évite les changements involontaires"),
            ("🧮", "Pavé avec calculs", "Préparez avec ÷ × − +"),
            ("👆", "Pas par appui long", "Changez le pas de la molette"),
            ("💱", "Devise adaptée", "¥ $ € ₩ selon votre région"),
            ("🔠", "Taille du texte", "Jusqu’à 1,5× et 2×"),
            ("🎛️", "Réglages du cadran", "Sensibilité et style"),
        ],
    },
    "it": {
        "h1": "Guida all'uso di Divigo",
        "catch": "Dividi il conto con la ghiera",
        "sub": "Inserisci il totale e le persone: la quota di ogni gruppo appare subito.<br>Appoggialo sul tavolo e controllate insieme.",
        "store": "Vedi su App Store",
        "h2": "Cosa fa ogni schermata",
        "more": "E c’è di più",
        "scenes": [
            ("Schermata principale", "Basta girare la ghiera", "Inserisci il totale e gira le ghiere delle persone. Fissa gli importi di B/C/D e il resto va ad A in automatico."),
            ("Impostazioni", "Nomi dai preset", "VIP, Capo, Oro, Premium e altri. Anche dimensione del testo e modalità aspetto."),
            ("Stile pannello", "Come piace a te", "Cambia luminosità, colore del testo, tono e sfondo in pelle all’istante."),
        ],
        "alts": ["Schermata principale con il totale, persone e importi di ogni gruppo e i passi della ghiera degli importi",
                 "Impostazioni con preset dei nomi, nomi dei livelli, impostazioni della manopola, modalità aspetto e dimensione testo",
                 "Foglio Stile pannello con luminosità, colore del testo, tono e sfondo"],
        "items": [
            ("🔒", "Blocco persone e totale", "Evita modifiche involontarie"),
            ("🧮", "Tastierino con calcoli", "Prepara il conto con ÷ × − +"),
            ("👆", "Passo con pressione lunga", "Cambia l’incremento della ghiera"),
            ("💱", "Valuta automatica", "¥ $ € ₩ secondo la regione"),
            ("🔠", "Dimensione testo", "Fino a 1,5× e 2×"),
            ("🎛️", "Impostazioni manopola", "Sensibilità e stile"),
        ],
    },
    "ko": {
        "h1": "Divigo 사용 설명서",
        "catch": "다이얼로 간단하게 더치페이",
        "sub": "합계와 인원수만 넣으면 구분별 금액이 바로 나옵니다<br>테이블 위에 올려놓고 다 함께 확인하세요",
        "store": "App Store에서 보기",
        "h2": "화면별로 할 수 있는 일",
        "more": "이런 것도 할 수 있습니다",
        "scenes": [
            ("메인 화면", "돌리기만 하면 정산", "합계를 넣고 인원수 다이얼을 돌리기만 하면 됩니다. B/C/D 금액을 정하면 나머지는 A에 자동으로 배정됩니다"),
            ("설정", "구분 이름은 프리셋에서", "대부호·사장·금·특상 등. 글자 크기와 화면 모드도 고를&nbsp;수&nbsp;있습니다"),
            ("패널 스타일", "취향에 맞는 모습으로", "밝기·글자 색상·농담과 가죽 배경을 그 자리에서 바꿀&nbsp;수&nbsp;있습니다"),
        ],
        "alts": ["메인 화면. 합계와 구분별 인원수·금액 패널, 금액 다이얼 단계",
                 "설정 화면. 구분 이름 프리셋과 구분 이름, 다이얼 설정·화면 모드·글자 크기",
                 "패널 스타일 시트. 밝기·글자 색상·농담·배경"],
        "items": [
            ("🔒", "인원수 잠금·전체 잠금", "실수로 바뀌는 것을 막습니다"),
            ("🧮", "키패드로 계산", "÷ × − +로 미리 계산"),
            ("👆", "길게 눌러 단계 설정", "금액 다이얼의 증감 폭 변경"),
            ("💱", "통화 자동 대응", "¥ $ € ₩ 등 지역에 맞춰"),
            ("🔠", "글자 크기", "표준의 1.5배·2배까지"),
            ("🎛️", "다이얼 설정", "감도와 스타일 조정"),
        ],
    },
    "zh-Hant": {
        "h1": "Divigo 使用說明",
        "catch": "轉動轉盤<wbr>輕鬆分帳",
        "sub": "輸入合計與人數，各級別的金額立即算出<br>放在桌上，大家一起確認",
        "store": "在 App Store 查看",
        "h2": "各畫面能做的事",
        "more": "還能做到這些",
        "scenes": [
            ("主畫面", "轉一轉<wbr>就分好帳", "輸入合計，<wbr>轉動人數轉盤即可。<wbr>決定B/C/D的金額後，<wbr>餘額自動<wbr>分配給A"),
            ("設定", "級別名稱<wbr>從預設選擇", "大富豪、社長、金、特級等。<wbr>文字大小與<wbr>外觀模式<wbr>也能選"),
            ("面板樣式", "換成<wbr>喜歡的樣子", "亮度、文字顏色、濃淡<wbr>與皮革背景，<wbr>當場就能變更"),
        ],
        "alts": ["主畫面。合計與各級別的人數、金額面板，以及金額轉盤的級距",
                 "設定畫面。級別名稱預設與級別名稱、轉盤設定、外觀模式、文字大小",
                 "面板樣式表單。亮度、文字顏色、濃淡與背景"],
        "items": [
            ("🔒", "人數鎖定・全部鎖定", "防止<wbr>不小心變動"),
            ("🧮", "數字鍵盤可計算", "用 ÷ × − + <wbr>先算好"),
            ("👆", "長按設定級距", "變更金額轉盤的<wbr>增減幅度"),
            ("💱", "自動對應貨幣", "¥ $ € ₩ 等<wbr>依地區顯示"),
            ("🔠", "文字大小", "最大到標準的<wbr>1.5倍・2倍"),
            ("🎛️", "轉盤設定", "調整<wbr>靈敏度與樣式"),
        ],
    },
}

BEGIN = "<!-- pop-front:begin -->"
END = "<!-- pop-front:end -->"


def front(site: str) -> str:
    t = T[site]
    country = LOCALES[site][1]
    img = [s["img"] for s in SCENES]
    alts = t["alts"]

    def phone(i, cls="", lazy=False):
        c = f"pop-phone{(' ' + cls) if cls else ''}"
        attr = ' loading="lazy"' if lazy else ""
        return (f'<div class="{c}"><img src="images/{img[i]}.webp" width="640" height="1391" '
                f'alt="{alts[i]}"{attr}></div>')

    scenes = []
    for i, (s, (tab, title, text)) in enumerate(zip(SCENES, t["scenes"])):
        scenes.append(f"""      <div class="pop-scene{s['class']}" style="--tone: {s['tone']}">
        <div class="pop-scene-text">
          <div class="pop-meta"><span class="pop-no">No.{i + 1:02d}</span><span class="pop-tab">{tab}</span></div>
          <h3>{title}</h3>
          <p>{text}</p>
        </div>
        <div class="pop-scene-view">{phone(i, lazy=True)}</div>
      </div>""")
    items = "\n".join(
        f'      <div class="pop-more-item"><span class="pop-emoji" aria-hidden="true">{e}</span>'
        f'<strong>{a}</strong><small>{b}</small></div>' for e, a, b in t["items"])
    scene_html = "\n".join(scenes)
    return f"""{BEGIN}
  <!-- 前段：画面写真でひと目で伝える。言葉は tools/dialsplit_front.py、画像は tools/dialsplit_shots.py で作る -->
  <section class="pop-hero">
    <div class="pop-hero-text">
      <div class="pop-hero-title">
        <img class="pop-hero-icon" src="../../../images/icon-dialsplit.png" alt="">
        <h1>{t['h1']}</h1>
      </div>
      <div class="pop-dial" aria-hidden="true"></div>
      <p class="pop-catch">{t['catch']}</p>
      <p class="pop-sub">{t['sub']}</p>
      <a class="pop-store" href="https://apps.apple.com/{country}/app/id{APP_ID}">{t['store']}</a>
    </div>
    <div class="pop-stage">
      <div class="pop-rings" aria-hidden="true"><i></i><i></i><i></i></div>
      {phone(1, 'pop-phone-left')}
      {phone(2, 'pop-phone-right')}
      {phone(0, 'pop-phone-center')}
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
  </section>
  {END}"""


def update_pages():
    for site in LOCALES:
        path = DOCS / site / "sumpo/DialSplit/dialsplit.html"
        html = path.read_text(encoding="utf-8")
        block = front(site)
        if BEGIN in html:
            html = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END), lambda _: block, html, flags=re.S)
        else:
            # 初回: 従来の page-header を前段に置き換える
            html, n = re.subn(r'  <div class="page-header">.*?\n  </div>\n', lambda _: "  " + block + "\n", html,
                              count=1, flags=re.S)
            if n != 1:
                sys.exit(f"page-header が見つかりません: {path}")
        html = html.replace('<main class="page">', '<main class="page pop-leather">')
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
    note = "（azukid.com の tools/dialsplit_front.py --swift で書き出す。手で直さない）\n"
    path.write_text(head + begin + note + "\n".join(lines) + "\n" + end + tail, encoding="utf-8")
    print("更新:", path)


if __name__ == "__main__":
    if "--swift" in sys.argv:
        update_swift(Path(sys.argv[sys.argv.index("--swift") + 1]))
    else:
        update_pages()
