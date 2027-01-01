// 新年のあいさつ（各言語トップの見出しの上に出す）。
// 閲覧者の端末の日付で 2027/1/1〜1/15 のあいだだけ表示し、1/16 からは何も出さない。
// 終わったらこのファイルと、各 index.html の <script src="../newyear.js…"> の行を消してよい。
(function () {
  var now = new Date();
  if (now < new Date(2027, 0, 1) || now >= new Date(2027, 0, 16)) return;

  // 花火: 中心から放射状に線と点を並べる
  function burst(x, y, r, n, color) {
    var s = '<g class="ny-twinkle" stroke="' + color + '" fill="' + color + '" stroke-width="1.6" stroke-linecap="round">';
    for (var i = 0; i < n; i++) {
      var a = Math.PI * 2 * i / n, c = Math.cos(a), d = Math.sin(a);
      var p = function (k) { return (x + c * r * k).toFixed(1) + ',' + (y + d * r * k).toFixed(1); };
      s += '<path d="M' + p(.3) + 'L' + p(.78) + '"/>';
      s += '<circle cx="' + p(1).replace(',', '" cy="') + '" r="1.7" stroke="none"/>';
    }
    return s + '</g>';
  }

  // 円を並べる: [[x, y, r], …]
  function dots(list, attr) {
    return '<g ' + attr + '>' + list.map(function (d) {
      return '<circle cx="' + d[0] + '" cy="' + d[1] + '" r="' + d[2] + '"/>';
    }).join('') + '</g>';
  }

  // 梅の花
  function plum(x, y, r, color) {
    var petals = [];
    for (var i = 0; i < 5; i++) {
      var a = Math.PI * 2 * i / 5 - Math.PI / 2;
      petals.push([(x + Math.cos(a) * r * .62).toFixed(1), (y + Math.sin(a) * r * .62).toFixed(1), r * .5]);
    }
    return dots(petals, 'fill="' + color + '"') + '<circle cx="' + x + '" cy="' + y + '" r="' + r * .24 + '" fill="#f6cf6a"/>';
  }

  // 四つ葉のクローバー
  function clover(x, y, k) {
    var leaf = '<path d="M0 0C-16-8-17-25-7-26-2-26 0-22 0-20 0-22 2-26 7-26 17-25 16-8 0 0Z"/>';
    return '<g transform="translate(' + x + ' ' + y + ') rotate(20) scale(' + k + ')">' +
      '<path d="M0 0Q4 22 16 34" fill="none" stroke="#7fc98a" stroke-width="3.5" stroke-linecap="round"/><g fill="#7fc98a">' +
      [0, 90, 180, 270].map(function (d) { return '<g transform="rotate(' + d + ')">' + leaf + '</g>'; }).join('') + '</g></g>';
  }

  var all = {
    // 日本: 初日の出と松、干支の未
    ja: {
      greet: '謹賀新年', year: '2027', note: '令和九年 未年',
      msg: '旧年中は大変お世話になりました。<br>本年もどうぞよろしくお願いいたします。',
      bg: 'linear-gradient(120deg,#fffaf0,#f8e9d0)', fg: '#3a2320', sub: '#775a50', key: '#b3261e',
      font: '"Hiragino Mincho ProN","Yu Mincho","Noto Serif JP",serif',
      art: '<circle cx="128" cy="66" r="54" fill="#d23a2e"/>' +
        '<g fill="none" stroke="#c9a04a" stroke-width="2"><path d="M8 128H212"/><path d="M28 134H192"/></g>' +
        '<g stroke="#3f6b4a" stroke-width="2.4" stroke-linecap="round"><path d="M36 128V84M36 94L18 78M36 94L54 78M36 84L24 62M36 84L48 62M36 84V56M36 106L16 96M36 106L56 96"/></g>' +
        '<g stroke="#4a3a36" stroke-width="5" stroke-linecap="round"><path d="M112 108V126M124 110V126M148 110V126M160 108V126"/></g>' +
        dots([[108, 92, 15], [122, 80, 16], [140, 78, 16], [156, 86, 16], [162, 100, 13], [146, 104, 15], [126, 105, 15], [110, 102, 12], [136, 92, 20]], 'fill="#fffdf8"') +
        '<ellipse cx="96" cy="84" rx="12" ry="15" fill="#4a3a36" transform="rotate(18 96 84)"/>' +
        dots([[94, 70, 8], [103, 70, 8], [99, 65, 7]], 'fill="#fffdf8"') +
        '<path d="M108 76c10-5 16 3 12 9-3 5-10 3-9-2" fill="none" stroke="#c9a04a" stroke-width="4" stroke-linecap="round"/>' +
        '<circle cx="93" cy="82" r="1.8" fill="#fff"/>'
    },
    // 英語圏: 年越しの花火
    en: {
      greet: 'Happy New Year', year: '2027',
      msg: 'Wishing you health, happiness, and a wonderful year ahead.',
      bg: 'linear-gradient(120deg,#131a3a,#2b2358)', fg: '#ffffff', sub: '#cdd0ea', key: '#f6cf6a',
      art: burst(138, 56, 46, 18, '#f6cf6a') + burst(62, 84, 30, 14, '#ff8fa3') + burst(190, 102, 24, 12, '#8fd3ff') + burst(58, 28, 16, 10, '#c5a8ff')
    },
    // ドイツ: 幸運のお守り（四つ葉・てんとう虫・蹄鉄）
    de: {
      greet: 'Frohes neues Jahr', year: '2027',
      msg: 'Viel Glück, Gesundheit und Erfolg im neuen Jahr!',
      bg: 'linear-gradient(120deg,#12382a,#1f5740)', fg: '#ffffff', sub: '#cfe5d8', key: '#f6cf6a',
      art: '<path d="M134 30C112 62 118 116 152 116S192 62 170 30" fill="none" stroke="#d9b25a" stroke-width="14" stroke-linecap="round"/>' +
        dots([[128, 56, 2.4], [128, 82, 2.4], [138, 104, 2.4], [166, 104, 2.4], [176, 82, 2.4], [176, 56, 2.4]], 'fill="#12382a"') +
        clover(70, 62, 1.25) +
        '<g transform="translate(108 118) rotate(-14)"><circle cx="-15" r="7" fill="#201a1a"/><ellipse rx="16" ry="12" fill="#e0483c"/><path d="M-13 0H16" stroke="#201a1a" stroke-width="1.8"/>' +
        dots([[-5, -6, 2.4], [6, -5, 2.4], [-5, 6, 2.4], [6, 5, 2.4]], 'fill="#201a1a"') + '</g>'
    },
    // スペイン: 年越しの鐘に合わせて食べる12粒のぶどう
    es: {
      greet: '¡Feliz Año Nuevo!', year: '2027',
      msg: 'Doce uvas, doce deseos: que se cumplan todos este año.',
      bg: 'linear-gradient(120deg,#3b1538,#6b2450)', fg: '#ffffff', sub: '#eccfe0', key: '#f6cf6a',
      art: '<path d="M130 32Q132 16 144 8" fill="none" stroke="#a9805a" stroke-width="5" stroke-linecap="round"/>' +
        '<path d="M132 28C146 8 172 8 186 24 174 42 148 44 132 28Z" fill="#7fb069"/>' +
        dots([[108, 44, 12.5], [130, 44, 12.5], [152, 44, 12.5], [97, 62, 12.5], [119, 62, 12.5], [141, 62, 12.5], [163, 62, 12.5], [108, 80, 12.5], [130, 80, 12.5], [152, 80, 12.5], [119, 98, 12.5], [141, 98, 12.5]], 'fill="#c3d977" stroke="#6b2450" stroke-width="1.5"') +
        dots([[104, 40, 2.6], [126, 40, 2.6], [148, 40, 2.6], [93, 58, 2.6], [115, 58, 2.6], [137, 58, 2.6], [159, 58, 2.6], [104, 76, 2.6], [126, 76, 2.6], [148, 76, 2.6], [115, 94, 2.6], [137, 94, 2.6]], 'fill="#f5fbd8"') +
        dots([[52, 40, 2.4], [66, 92, 3], [204, 74, 3], [188, 112, 2.2], [40, 72, 2]], 'class="ny-twinkle" fill="#f6cf6a"')
    },
    // フランス: 年明けに下で祝福を交わすヤドリギ
    fr: {
      greet: 'Bonne année', year: '2027',
      msg: 'Et surtout, bonne santé ! Nos meilleurs vœux pour cette nouvelle année.',
      bg: 'linear-gradient(120deg,#16294d,#2a4a7c)', fg: '#ffffff', sub: '#d2ddf0', key: '#f0d48a',
      art: '<path d="M130 0V26" stroke="#d9534a" stroke-width="4"/>' +
        '<g fill="none" stroke="#9dbb7a" stroke-width="4" stroke-linecap="round"><path d="M130 26Q118 52 92 68M130 26Q142 52 168 68M130 26V84"/></g>' +
        '<g fill="#a9cc86">' + [[92, 68, 50], [92, 68, 110], [168, 68, -50], [168, 68, -110], [130, 84, 28], [130, 84, -28], [110, 52, 95], [150, 52, -95]].map(function (l) {
          return '<path transform="translate(' + l[0] + ' ' + l[1] + ') rotate(' + l[2] + ')" d="M0 0C-12 12-11 34 0 44 11 34 12 12 0 0Z"/>';
        }).join('') + '</g>' +
        dots([[90, 68, 6.5], [101, 73, 6.5], [168, 68, 6.5], [158, 74, 6.5], [125, 85, 6.5], [136, 87, 6.5], [131, 76, 6.5]], 'fill="#fffdf4"') +
        '<path d="M130 24C112 8 100 16 106 26S122 30 130 24C148 8 160 16 154 26S138 30 130 24Z" fill="#d9534a"/>'
    },
    // イタリア: 富を招くレンズ豆（金貨に見立てる）と幸運の赤
    it: {
      greet: 'Buon Anno', year: '2027',
      msg: 'Tanti auguri per un anno di salute, serenità e fortuna!',
      bg: 'linear-gradient(120deg,#7d1420,#b3262f)', fg: '#ffffff', sub: '#f8d5d2', key: '#f8d47a',
      art: '<path d="M72 78C80 52 180 52 188 78Z" fill="#c98d3c"/>' +
        '<g fill="#e5b25a" stroke="#a86f28" stroke-width="1">' + [[88, 74], [104, 68], [120, 64], [137, 63], [154, 66], [170, 72], [97, 77], [113, 74], [130, 72], [147, 74], [162, 77]].map(function (l) {
          return '<ellipse cx="' + l[0] + '" cy="' + l[1] + '" rx="8.5" ry="5"/>';
        }).join('') + '</g>' +
        '<path d="M62 78H198C196 108 168 124 130 124S64 108 62 78Z" fill="#fff6e6"/><path d="M68 92Q130 104 192 92" fill="none" stroke="#3d8b57" stroke-width="4"/><path d="M106 124H154V131H106Z" fill="#fff6e6"/>' +
        '<g class="ny-twinkle" fill="#f8d47a">' + [[84, 34, 20], [116, 18, -24], [150, 36, 12], [182, 20, -14], [52, 50, -30], [204, 52, 24]].map(function (l) {
          return '<ellipse cx="' + l[0] + '" cy="' + l[1] + '" rx="8" ry="4.6" transform="rotate(' + l[2] + ' ' + l[0] + ' ' + l[1] + ')"/>';
        }).join('') + '</g>'
    },
    // 韓国: 新年の日の出（해돋이）と色とりどりの帯（セクトン）。干支は旧正月からなので出さない
    ko: {
      greet: '새해 복 많이 받으세요', year: '2027',
      msg: '새해에도 건강하시고 뜻하시는 일 모두 이루시길 바랍니다.',
      bg: 'linear-gradient(120deg,#fff6ea,#ffdcc2)', fg: '#3b2530', sub: '#765560', key: '#c2352b',
      art: '<g stroke="#f2a65a" stroke-width="4" stroke-linecap="round" class="ny-twinkle"><path d="M130 30V14M94 40L84 26M166 40L176 26M70 66L54 58M190 66L206 58"/></g>' +
        '<path d="M84 94a46 46 0 0 1 92 0Z" fill="#e4513b"/>' +
        '<g fill="none" stroke="#3d6f9e" stroke-width="4" stroke-linecap="round"><path d="M34 96q12-8 24 0t24 0 24 0 24 0 24 0 24 0 24 0"/><path d="M58 107q12-8 24 0t24 0 24 0 24 0 24 0"/></g>' +
        ['#c2352b', '#f0b93a', '#3f8f6b', '#3d6f9e', '#fffdf8', '#e58aa0', '#c2352b', '#f0b93a', '#3f8f6b', '#3d6f9e'].map(function (c, i) {
          return '<path fill="' + c + '" d="M' + (30 + i * 18) + ' 118h18v14h-18z"/>';
        }).join('')
    },
    // 台湾・香港: 元旦の花火と梅。干支や春節の言い回しは旧正月（2/6）のものなので使わない
    'zh-Hant': {
      greet: '新年快樂', year: '2027', note: '元旦',
      msg: '祝您新的一年平安健康、萬事如意。',
      bg: 'linear-gradient(120deg,#4a1030,#86203c)', fg: '#ffffff', sub: '#f3cfd6', key: '#f6cf6a',
      font: '"Songti TC","Noto Serif TC","PMingLiU",serif',
      art: burst(92, 50, 38, 16, '#f6cf6a') + burst(40, 92, 20, 12, '#ffb08a') +
        '<g fill="none" stroke="#2a0a1a" stroke-linecap="round"><path d="M216 136Q176 118 158 88T126 62" stroke-width="6"/><path d="M178 112Q150 116 122 108M164 96Q182 74 184 46" stroke-width="4"/></g>' +
        plum(126, 62, 13, '#ffd9e0') + plum(184, 46, 15, '#ffffff') + plum(160, 86, 15, '#ffffff') + plum(122, 108, 14, '#ffffff') + plum(192, 82, 12, '#ffd9e0') + plum(156, 116, 11, '#ffd9e0')
    }
  };

  var t = all[document.documentElement.lang];
  if (!t) return;

  var css =
    '.ny{display:grid;grid-template-columns:1fr 220px;grid-template-rows:1fr auto auto 1fr;column-gap:16px;padding:16px 24px 16px 32px;margin-bottom:36px;border-radius:20px;box-shadow:var(--shadow);overflow:hidden}' +
    '.ny-year{grid-area:2/1;align-self:end;font-size:1.125rem;font-weight:700;letter-spacing:.14em;line-height:1.4}' +
    '.ny-note{margin-left:.8em;font-size:.8125rem;font-weight:600;letter-spacing:.08em}' +
    '.ny-body{grid-area:3/1}' +
    '.ny-greet{font-size:2.25rem;font-weight:700;line-height:1.3;text-wrap:balance}' +
    '.ny-msg{margin-top:6px;font-size:.9375rem;line-height:1.6;text-wrap:pretty}' +
    '.ny-art{grid-area:1/2/5/3;align-self:center;width:100%;height:auto;display:block}' +
    ':lang(ja) .ny-greet,:lang(zh-Hant) .ny-greet{letter-spacing:.12em}' +
    ':lang(ko) .ny-body{word-break:keep-all}' +
    '.ny-twinkle{animation:ny-twinkle 3.2s ease-in-out infinite alternate}' +
    '.ny-twinkle:nth-of-type(even){animation-delay:-1.6s}' +
    '@keyframes ny-twinkle{from{opacity:1}to{opacity:.45}}' +
    '@media (prefers-reduced-motion:reduce){.ny-twinkle{animation:none}}' +
    '@media (max-width:600px){.ny{grid-template-columns:1fr 132px;grid-template-rows:auto auto;padding:14px 18px 18px;margin-bottom:28px}' +
    '.ny-year{grid-area:1/1}.ny-note{display:block;margin-left:0}.ny-art{grid-area:1/2}.ny-body{grid-area:2/1/3/3}.ny-greet{font-size:1.75rem}}';

  document.currentScript.insertAdjacentHTML('beforebegin',
    '<style>' + css + '</style>' +
    '<div class="ny" style="background:' + t.bg + ';color:' + t.fg + '">' +
      '<p class="ny-year" style="color:' + t.key + '">' + t.year + (t.note ? '<span class="ny-note">' + t.note + '</span>' : '') + '</p>' +
      '<div class="ny-body"><p class="ny-greet"' + (t.font ? " style='font-family:" + t.font + "'" : '') + '>' + t.greet + '</p>' +
      '<p class="ny-msg" style="color:' + t.sub + '">' + t.msg + '</p></div>' +
      '<svg class="ny-art" viewBox="0 0 220 140" aria-hidden="true">' + t.art + '</svg>' +
    '</div>');
})();
