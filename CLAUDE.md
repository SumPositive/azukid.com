# azukid.com 編集ガイド

静的 HTML サイト（GitHub Pages、`.nojekyll`）。ビルド不要。`docs/style.css` 共通スタイル。

## 基本ルール
- HTML/CSS の変更は必要に応じて **jp / en 両方** に反映する
  - `docs/jp/...` と `docs/en/...` は対になっている
- ビルド・コミット・push は **ユーザー側で実施** するので Claude は実行しない
- コミットメッセージは日本語
- 製品情報（バージョン・公開状態・新アプリなど）を更新したら、**ニュースも更新**する（「ヘッドラインニュース」を参照）

## 公開アプリパネルのバージョンバッジ

ホーム（`docs/jp/index.html` / `docs/en/index.html`）の各 `app-card` にある `app-card-versions` 内のバッジ。

### 標準パターン
```html
<div class="app-card-versions">
  <span class="app-card-version app-card-version-live">X.Y.Z 公開中</span>
  <!-- 審査中バージョン -->
  <!-- <span class="app-card-version app-card-version-review">x.x.x 審査中</span> -->
</div>
```
- `app-card-version-live` — 青（accent）：「公開中 / Live」
- `app-card-version-review` — オレンジ（yellow）：「審査中 / In Review」
- `app-card-version-working` — グレー（text-3）：「作業中 / Working」（実装中・未提出）
- 該当しない状態はコメントアウトしてプレースホルダ `x.x.x` で残す

状態の進行順：作業中（gray）→ 審査提出中／審査中（orange）→ 公開中（blue）

### よくある依頼パターン

**「アプリX Y.Z 公開中にして、審査中は削除」**
→ live を Y.Z に更新、review 行をコメントアウト（jp/en 両方）

**「アプリX Y.Z 審査中を表示」**
→ コメントアウトしてある review 行を有効化、バージョン更新（jp/en 両方）

**「アプリX Y.Z 公開中、履歴にも追記」**
→ 上記に加えて取扱説明 `docs/jp/sumpo/<App>/<app>.html` の履歴テーブルに行追加
  （en 側も対応）。日付・内容はユーザーに確認

### 文言対応表
| jp | en |
|---|---|
| 公開中 | Live |
| 審査中 | In Review |
| 審査提出中 | Submitted |
| 作業中 | Working |
| βテスト中 | Beta |

## ヘッドラインニュース

各言語トップの見出しの上（新年のあいさつの下）に出す告知欄。内容は `docs/news.js` 先頭の `NEWS` だけを書き換える。

- `from` / `until` — 掲載期間（閲覧者の端末の日付で判定、終了日の当日まで表示）
- `href` — リンク先（各言語の `index.html` からの相対パス、または `https://…`）
- `ja` / `en` / `de` … — 見出し。書いていない言語では、そのニュースを出さない
- 上から最大 3 件。該当がなければ欄ごと表示しない

### 製品情報を更新したら、ニュースも必ず更新する

指示に「ニュースも」と書かれていなくても、次の変更をしたら同じ作業の中で `docs/news.js` を更新し、変えた見出しを報告する。

| 製品情報の変更 | ニュース |
|---|---|
| 新しいアプリの掲載 | 「新アプリ「〇〇」を公開。（特長を一言）」 |
| バージョンを公開中にした | 「〇〇 X.Y.Z を公開。（主な変更を一言）」 |
| バージョン・対応 OS などを準備中／審査中にした | 「〇〇 X.Y.Z を準備中。（主な変更を一言）」 |
| 準備中／審査中の表示を取り下げた | そのニュースを削除 |

- 同じアプリ・同じバージョンのニュースが既にあれば、行を増やさず書き換えて先頭へ移す（準備中 → 公開）
- 新しいものを先頭に置く。`from` は更新した日、`until` は指定がなければ公開が約 1 か月後、準備中が約 2 か月後
- 終了日を過ぎたものは、更新のついでに削除する
- 見出しは ja / en の両方を書く。他言語のトップや取扱説明も更新したときは、その言語も書く
- 「主な変更」は取扱説明の履歴テーブルにある内容から選び、書かれていないことは足さない
- 誤字修正、画像の差し替え、ビルド番号だけの変更など、利用者に知らせる内容がないものは対象外

## 取扱説明ページの履歴テーブル

`docs/jp/sumpo/<App>/<app>.html` の `<h2>履歴</h2>` セクション内テーブル。

```html
<tr><td>X.Y.Z</td><td>YYYY/M/D</td><td>変更内容</td></tr>
```

en 側にも対応する英訳行を追加する。日付未定なら `TBD`。

## BYOD の説明資料（PDF）

`docs/jp/sumpo/BYOD/slide/*.pdf` は **`GitLocal/BYOD/slide/` のコピー**。原本を更新したらコピーし直す。

```
cp ~/GitLocal/BYOD/slide/*.pdf ~/GitLocal/azukid.com/docs/jp/sumpo/BYOD/slide/
chmod 644 ~/GitLocal/azukid.com/docs/jp/sumpo/BYOD/slide/*.pdf
```

原本は mode 700 のため、**コピー後に 644 へ変更**しないと GitHub Pages で配信されない。

## BYOD の設計書

`docs/jp/sumpo/BYOD/DESIGN.md` は **`GitLocal/BYOD/DESIGN.md` のコピー**。原本を更新したらコピーし直す。

```
cp ~/GitLocal/BYOD/DESIGN.md ~/GitLocal/azukid.com/docs/jp/sumpo/BYOD/DESIGN.md
```

`design.html` が同ディレクトリの `DESIGN.md` を fetch して描画する（インライン JS の簡易 Markdown レンダラ、外部ライブラリなし）。
`.nojekyll` のため `.md` は GitHub Pages で描画されず、直接開くとプレーンテキストになる。

- 対応記法は DESIGN.md で実際に使っているものだけ（見出し / 表 / コードブロック / 引用 / リスト / 強調 / リンク / 水平線）
- **コードブロック内で `**` を使わない**（リテラルのまま表示される）

## テーマ切替

- `data-theme="light" | "dark"` 属性 + `localStorage` で永続化
- 全ページに anti-flash inline script と `theme.js` 参照あり
- 新規ページ作成時は既存ページのヘッダー構造をコピーする

## 主要ディレクトリ

```
docs/
├── jp/                  — 日本語ページ
│   ├── index.html       — ホーム（公開アプリパネル含む）
│   └── sumpo/
│       ├── index.html   — 作者自己紹介
│       ├── contact.html — お問い合わせ
│       └── <App>/<app>.html  — 各アプリ取扱説明
├── en/                  — 英語ページ（jp と対構造）
├── style.css            — 全ページ共通スタイル
├── theme.js             — ダーク/ライト切替
└── images/              — アイコン・画像
```
