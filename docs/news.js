// ヘッドラインニュース（各言語トップの見出しの上、新年のあいさつの下に出す）
// 更新するときは、この NEWS だけを書き換える（各 index.html の変更は不要）
//   from  : 掲載開始日（この日から表示。行頭の日付にも使う）
//   until : 掲載終了日（この日まで表示。省略すると消すまで表示）
//   href  : リンク先（各言語の index.html からの相対パス、または https://…。省略可）
//   ja, en, de, es, fr, it, ko, 'zh-Hant' : 見出し。書いていない言語では、そのニュースを出さない
// 上に書いたものから順に最大 3 件。出すものがなければ欄ごと表示しない
(function () {
  var NEWS = [
    {
      from: '2027/1/2', until: '2027/2/28', href: 'sumpo/Sokone/sokone.html',
      ja: '底値メモ 1.1.0 を準備中。容量の違う商品も、換算して買いどきを比較',
      en: 'Sokone 1.1.0 is in preparation: compare prices across different package sizes'
    },
    {
      from: '2027/1/1', until: '2027/2/28', href: 'sumpo/Nenrin/nenrin.html',
      ja: '和暦年齢メモの Android 対応を準備中',
      en: '和暦年齢メモ (Nenrin) for Android is in preparation'
    },
    {
      from: '2026/12/25', until: '2027/1/31', href: 'sumpo/Sokone/sokone.html',
      ja: '新アプリ「底値メモ」を公開。今日の価格を購入履歴と比べて買いどきを確認',
      en: 'New app: Sokone. Compare today’s price with what you paid before'
    }
  ];

  // ここから下は表示の処理
  var MAX = 3;
  var TITLES = {
    ja: 'ニュース', en: 'News', de: 'Neuigkeiten', es: 'Novedades',
    fr: 'Actualités', it: 'Novità', ko: '새 소식', 'zh-Hant': '最新消息'
  };
  var lang = document.documentElement.lang;
  var now = new Date();

  // 掲載期間内で、この言語の見出しがあるものだけを選ぶ
  var items = NEWS.filter(function (n) {
    if (!n[lang] || now < new Date(n.from)) return false;
    if (!n.until) return true;
    var end = new Date(n.until);
    end.setDate(end.getDate() + 1); // 終了日の当日いっぱいまで表示
    return now < end;
  }).slice(0, MAX);
  if (!items.length) return;

  // 要素を作る（見出しは文字列として入れる）
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    e.className = cls;
    if (text) e.textContent = text;
    return e;
  }

  var box = el('section', 'news');
  box.setAttribute('aria-label', TITLES[lang]);
  box.appendChild(el('p', 'news-title', TITLES[lang]));
  var list = box.appendChild(el('ul', 'news-list'));
  items.forEach(function (n) {
    var row = el(n.href ? 'a' : 'div', 'news-item');
    if (n.href) row.href = n.href;
    row.appendChild(el('time', 'news-date', new Date(n.from).toLocaleDateString(lang, { month: 'numeric', day: 'numeric' })));
    row.appendChild(el('span', 'news-text', n[lang]));
    list.appendChild(el('li', '')).appendChild(row);
  });

  var me = document.currentScript;
  me.parentNode.insertBefore(box, me);
})();
