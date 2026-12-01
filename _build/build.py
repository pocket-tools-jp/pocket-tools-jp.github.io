# -*- coding: utf-8 -*-
"""おまもりカルテのサイトを作る（トップ・猫/犬/子どもの入口・病気ごとのまとめ・記録表・呼吸数カウンター・アプリ5本）。

使い方: python -I -X utf8 _build/build.py   （リポジトリの直下で実行）
- このフォルダ（_build）は先頭が「_」なので GitHub Pages では公開されない。
- 見た目は _build/site.css が正。実行すると /assets/site.css に書き出す。
- アプリのページの中身は _build/apps_data.py が正。
- 英語のアプリページ3本と英語のカウンターもここで作る（中身は apps_data.py の EN_APPS）。
- 英語のプライバシー・サポート・獣医さん向け資料は作らない（手書きのまま）。
"""
import hashlib, html as _html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apps_data import APPS, EN_APPS  # noqa: E402

BASE = "https://omamorikarte.com"
SITE = "おまもりカルテ"
OPERATOR = "おまもりカルテ"
ORG = {"@type": "Organization", "name": OPERATOR, "alternateName": "Omamori Karte", "url": BASE + "/"}
TODAY = "2026-12-01"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GA = "G-S0J031RBH2"

# 色 = (アクセント, 濃い色, うすい地色)。
AI = "#4A3F35"      # 文字の濃い茶
MAIN = "#F4A259"    # あんず色（親ブランドの色）
COLORS = {
    "brand": (MAIN, AI, "#FDF1E1"),
    "jinzo": ("#F5BE3D", "#4A3B12", "#FBF1D3"),
    "tonyo": ("#45A899", "#0E4A42", "#E1F1ED"),
    "kojosen": ("#9B8CC4", "#3E3560", "#ECE8F7"),
    "shinzo": ("#E37465", "#5C1F18", "#FBE6E2"),
    "allergy": ("#7CB08A", "#2F5A3A", "#E3F0E6"),
}
# 病気のまとめページ → (色, 顔)
ICON = {
    "/neko/jinzo/": ("jinzo", "cat"), "/neko/tonyo/": ("tonyo", "cat"), "/neko/kojosen/": ("kojosen", "cat"),
    "/inu/shinzo/": ("shinzo", "dog"), "/inu/jinzo/": ("jinzo", "dog"), "/inu/tonyo/": ("tonyo", "dog"),
    "/kodomo/allergy/": ("allergy", "sprout"),
}
FACE = {"neko": "cat", "inu": "dog", "kodomo": "sprout"}
APP_SLUGS = [a["slug"] for a in APPS]
# アプリ → (色, 動物の入口, 病気のまとめ, まとめの短い名前, 画面画像の枚数)
APP_META = {
    "nyanjin": ("jinzo", ("猫", "/neko/"), "/neko/jinzo/", "腎臓病", 5),
    "nyanto": ("tonyo", ("猫", "/neko/"), "/neko/tonyo/", "糖尿病", 5),
    "nyanko": ("kojosen", ("猫", "/neko/"), "/neko/kojosen/", "甲状腺機能亢進症", 5),
    "wanshin": ("shinzo", ("犬", "/inu/"), "/inu/shinzo/", "心臓病", 5),
    "arekko": ("allergy", ("子ども", "/kodomo/"), "/kodomo/allergy/", "食物アレルギー", 4),
}

SPRITE = """<svg class="sprite" aria-hidden="true" focusable="false">
<symbol id="omamori" viewBox="0 0 100 150">
<path d="M33 40H67L85 58V136Q85 145 76 145H24Q15 145 15 136V58Z" style="fill:var(--o,#4A3F35)"/>
<path d="M36 47H64L78 61V134Q78 138 74 138H26Q22 138 22 134V61Z" style="fill:none;stroke:#fff;stroke-opacity:.5;stroke-width:1.6;stroke-dasharray:3 4;stroke-linecap:round"/>
<circle cx="50" cy="50" r="3.6" style="fill:#fff"/>
<path d="M50 30V50" style="fill:none;stroke:var(--cord,var(--ink,#4A3F35));stroke-width:4;stroke-linecap:round"/>
<path d="M50 30C40 11 22 17 30 29C35 36 46 34 50 30C54 34 65 36 70 29C78 17 60 11 50 30Z" style="fill:none;stroke:var(--cord,var(--ink,#4A3F35));stroke-width:4;stroke-linejoin:round"/>
</symbol>
<symbol id="face-cat" viewBox="0 0 100 100">
<path d="M24 46L20 22L38 34Q50 29 62 34L80 22L76 46Q84 56 82 67Q78 88 50 90Q22 88 18 67Q16 56 24 46Z" style="fill:#fff;stroke:var(--ink,#4A3F35);stroke-width:5;stroke-linejoin:round"/>
<path d="M34 60Q38 65 42 60M58 60Q62 65 66 60" style="fill:none;stroke:var(--ink,#4A3F35);stroke-width:4.5;stroke-linecap:round"/>
<path d="M50 65V68.5" style="stroke:var(--ink,#4A3F35);stroke-width:4;stroke-linecap:round"/>
<path d="M43 70Q50 76 57 70" style="fill:none;stroke:var(--ink,#4A3F35);stroke-width:3.5;stroke-linecap:round"/>
</symbol>
<symbol id="face-dog" viewBox="0 0 100 100">
<g style="fill:#fff;stroke:var(--ink,#4A3F35);stroke-width:5;stroke-linejoin:round;stroke-linecap:round">
<path d="M28 34Q31 19 50 19Q69 19 72 34Q80 44 78 58Q74 81 50 83Q26 81 22 58Q20 44 28 34Z"/>
<path d="M30 23Q15 26 13 44Q12 59 22 61Q29 62 30 50Z"/><path d="M70 23Q85 26 87 44Q88 59 78 61Q71 62 70 50Z"/></g>
<path d="M34 52Q38 57 42 52M58 52Q62 57 66 52" style="fill:none;stroke:var(--ink,#4A3F35);stroke-width:4.5;stroke-linecap:round"/>
<path d="M45.5 61Q50 57.5 54.5 61Q53 65.5 50 65.5Q47 65.5 45.5 61Z" style="fill:var(--ink,#4A3F35)"/>
<path d="M50 65.5V69" style="stroke:var(--ink,#4A3F35);stroke-width:4;stroke-linecap:round"/>
<path d="M43 71Q50 77 57 71" style="fill:none;stroke:var(--ink,#4A3F35);stroke-width:3.5;stroke-linecap:round"/>
</symbol>
<symbol id="face-sprout" viewBox="0 0 100 100">
<g style="fill:#fff;stroke:var(--ink,#4A3F35);stroke-width:5;stroke-linejoin:round;stroke-linecap:round">
<path d="M47 52Q30 50 24 36Q22 30 27 28Q42 24 48 40Q50 46 47 52Z"/><path d="M53 52Q70 50 76 36Q78 30 73 28Q58 24 52 40Q50 46 53 52Z"/>
<path d="M50 52V66" style="fill:none"/>
<path d="M30 66H70L66 84Q65 88 60 88H40Q35 88 34 84Z"/><path d="M27 66H73"/></g>
<path d="M42 74Q44 76.5 46 74M54 74Q56 76.5 58 74M46 79Q50 82 54 79" style="fill:none;stroke:var(--ink,#4A3F35);stroke-width:3.5;stroke-linecap:round"/>
</symbol>
<symbol id="ic-counter" viewBox="0 0 40 40">
<circle cx="20" cy="20" r="15" style="fill:#FBE6E2;stroke:#4A3F35;stroke-width:2.4"/>
<circle cx="20" cy="20" r="6" style="fill:#E37465"/>
</symbol>
<symbol id="ic-sheet" viewBox="0 0 40 40">
<rect x="8" y="4" width="24" height="32" rx="3" style="fill:#fff;stroke:#4A3F35;stroke-width:2.4"/>
<path d="M8 13H32M16 13V36M13 20H28M13 26H28M13 31H28" style="fill:none;stroke:#4A3F35;stroke-width:1.6;stroke-opacity:.55"/>
</symbol>
</svg>"""

PIC_COUNTER = """<svg viewBox="0 0 220 120" role="img" aria-label="呼吸数カウンターの絵">
<rect x="18" y="14" width="184" height="92" rx="16" fill="#fff"/>
<text x="70" y="48" text-anchor="middle" font-size="26" font-weight="700" fill="#4A3F35">12</text>
<text x="70" y="64" text-anchor="middle" font-size="9" fill="#6F685E">タップした回数</text>
<text x="150" y="48" text-anchor="middle" font-size="26" font-weight="700" fill="#4A3F35">18</text>
<text x="150" y="64" text-anchor="middle" font-size="9" fill="#6F685E">残り秒</text>
<rect x="34" y="72" width="152" height="26" rx="13" fill="#E37465"/>
<text x="110" y="89.5" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">呼吸1回ごとにタップ</text>
</svg>"""


def pic_sheet(tint, head, marks):
    """記録表の小さな絵。head = 列の見出し、marks = (列, 行, 文字)。"""
    n = len(head)
    w = 164.0 / n
    out = ['<svg viewBox="0 0 220 120" role="img" aria-label="記録表の絵">',
           '<rect x="18" y="10" width="184" height="100" rx="4" fill="#fff"/>',
           '<rect x="28" y="20" width="164" height="16" fill="%s"/>' % tint]
    for i, t in enumerate(head):
        out.append('<text x="%.1f" y="31.5" text-anchor="middle" font-size="8" font-weight="700" fill="#34312C">%s</text>' % (28 + w * i + w / 2, t))
    d = ["M28 20H192V100H28Z"]
    for r in range(1, 5):
        d.append("M28 %dH192" % (20 + 16 * r))
    for i in range(1, n):
        d.append("M%.1f 20V100" % (28 + w * i))
    out.append('<path d="%s" fill="none" stroke="#9A9388" stroke-width="1"/>' % "".join(d))
    for c, r, t in marks:
        out.append('<text x="%.1f" y="%d" text-anchor="middle" font-size="10" fill="#4A3F35" font-weight="700">%s</text>'
                   % (28 + w * c + w / 2, 20 + 16 * r + 12, t))
    out.append("</svg>")
    return "".join(out)


COUNTER_JS = """<script>
(function(){
  var DUR=30, n=0, left=DUR, t=null, run=false;
  var $=function(id){return document.getElementById(id)};
  var tap=$('tap'), cnt=$('count'), tm=$('time'), res=$('result'), st=$('start'), rs=$('reset');
  function show(){cnt.textContent=n; tm.textContent=left;}
  function end(){clearInterval(t); run=false; tap.disabled=true; tap.classList.remove('on');
    res.innerHTML=MSG.done.replace('{n}',n).replace('{m}',n*2); res.hidden=false; st.hidden=true; rs.hidden=false;}
  st.onclick=function(){n=0; left=DUR; show(); res.hidden=true; run=true; tap.disabled=false; tap.classList.add('on'); st.hidden=true; rs.hidden=false;
    t=setInterval(function(){left--; show(); if(left<=0) end();},1000);};
  rs.onclick=function(){clearInterval(t); run=false; n=0; left=DUR; show(); res.hidden=true; tap.disabled=true; tap.classList.remove('on'); st.hidden=false; rs.hidden=true;};
  tap.onclick=function(){ if(!run) return; n++; show(); if(navigator.vibrate) navigator.vibrate(15); };
  document.addEventListener('keydown',function(e){ if(e.code==='Space'&&run){e.preventDefault(); tap.click();} });
  $('dark').onclick=function(){document.body.classList.toggle('night');};
  show();
})();
</script>"""

PAGES = []  # 作ったページのパス
CSS_VER = ""


def esc(s):
    return _html.escape(s, quote=True)


def badge(color, face, cls=""):
    """顔のまるいバッジ。色は病気ごと、brand はあんず色。"""
    acc, dark, _ = COLORS[color]
    return ('<span class="fb%s" style="--o:%s;--ink:%s"><svg viewBox="0 0 100 100" aria-hidden="true"><use href="#face-%s"/></svg></span>'
            % ((" " + cls) if cls else "", acc, dark, face))


def face_svg(face):
    return '<svg viewBox="0 0 100 100" aria-hidden="true"><use href="#face-%s"/></svg>' % face


def logo(foot=False, lang="ja"):
    style = "--o:#F4A259;--cord:#B5672A"
    line = "#fff"
    return ('<a class="logo" href="/"><svg viewBox="0 0 100 150" style="%s" aria-hidden="true"><use href="#omamori"/>'
            '<path d="M37 86H63M37 102H63M37 118H54" style="fill:none;stroke:%s;stroke-width:6;stroke-linecap:round"/></svg>%s</a>' % (style, line, SITE if lang == "ja" else "Omamori Karte"))


def crumbs_html(crumbs):
    parts = ['<a href="/">%s</a>' % SITE]
    for name, href in crumbs[:-1]:
        parts.append('<a href="%s">%s</a>' % (href, name))
    parts.append(crumbs[-1][0])
    return '<p class="crumb">' + "<span>›</span>".join(parts) + "</p>"


def crumbs_ld(crumbs):
    items = [{"@type": "ListItem", "position": 1, "name": SITE, "item": BASE + "/"}]
    for i, (name, href) in enumerate(crumbs, start=2):
        items.append({"@type": "ListItem", "position": i, "name": name, "item": BASE + href})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def hero_sub(path, crumbs, h1, tag, color):
    seg = path.strip("/").split("/")[0]
    deco = badge(*ICON[next(k for k in ICON if path.startswith(k))], cls="big") if any(path.startswith(k) for k in ICON) \
        else badge(color, FACE.get(seg, "cat"), cls="big")
    return "\n".join([
        '<div class="hero-sub"><div class="in">',
        '  <div class="copy">',
        "    " + (crumbs_html(crumbs) if crumbs else ""),
        "    <h1>%s</h1>" % h1,
        '    <p class="tag">%s</p>' % tag,
        "  </div>",
        "  " + deco,
        "</div></div>"])


FOOT_COLS = [
    ("猫", [("腎臓病", "/neko/jinzo/"), ("糖尿病", "/neko/tonyo/"), ("甲状腺機能亢進症", "/neko/kojosen/"), ("呼吸数カウンター", "/neko/kokyusu/")]),
    ("犬", [("心臓病", "/inu/shinzo/"), ("腎臓病", "/inu/jinzo/"), ("糖尿病", "/inu/tonyo/"), ("呼吸数カウンター", "/inu/kokyusu/")]),
    ("子ども・アプリ", [("食物アレルギー", "/kodomo/allergy/")] + [(a["name"], "/%s/" % a["slug"]) for a in APPS]),
]


def footer_html(privacy=None):
    cols = []
    for title, links in FOOT_COLS:
        lis = "".join('<li><a href="%s"%s>%s</a></li>' % (h, "", n) for n, h in links)
        cols.append("    <div><b>%s</b><ul>%s</ul></div>" % (title, lis))
    return "\n".join([
        '<footer class="site-foot"><div class="in">',
        "  " + logo(foot=True),
        '  <div class="foot-cols">', "\n".join(cols), "  </div>",
        '  <p class="foot-meta"><a href="/kiroku/">記録のしかた・道具の一覧</a>　<a href="%s">プライバシーポリシー・お問い合わせ</a><br>English: <a href="/kidney-notes/" lang="en">Kidney Notes</a>　<a href="/heart-notes/" lang="en">Heart Notes</a>　<a href="/diabetes-notes/" lang="en">Diabetes Notes</a><br>© %s　最終更新 %s</p>'
        % (privacy or BASE + "/pocket-tools-jp/privacy.html", OPERATOR, TODAY),
        "</div></footer>"])


def footer_en(made, links):
    """links: (名前, href) … そのアプリのサポートやプライバシー。"""
    apps = "".join('<li><a href="/%s/">%s</a></li>' % (a["slug"], a["name"]) for a in EN_APPS)
    apps += '<li><a href="/tools/breathing-counter/">Breathing Rate Counter</a></li>'
    this = "".join('<li><a href="%s">%s</a></li>' % (h, n) for n, h in links)
    return "\n".join(x for x in [
        '<footer class="site-foot"><div class="in">',
        "  " + logo(foot=True, lang="en"),
        '  <div class="foot-cols">',
        "    <div><b>Apps</b><ul>%s</ul></div>" % apps,
        ("    <div><b>Help</b><ul>%s</ul></div>" % this) if this else "",
        '    <div><b lang="ja">日本語</b><ul><li><a href="/" lang="ja">おまもりカルテ</a></li></ul></div>',
        "  </div>",
        '  <p class="foot-meta">Omamori Karte — %s</p>' % made,
        "</div></footer>"] if x)


def write_page(path, title, desc, h1, tag, body, crumbs=None, color="brand", extra_ld=None, scripts="",
               hero=None, alternates=None, privacy=None, wrap=True, extra_css="", lang="ja", foot=None, nav=None, wide=False):
    """hero を渡さなければ下層ページの見出し帯を作る。wrap=True で本文を .page（読みやすい幅）に入れる。"""
    accent, dark, soft = COLORS[color]
    url = BASE + path
    lds = []
    if path == "/":
        lds.append(dict({"@context": "https://schema.org"}, **ORG))
        lds.append({"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE + "/", "inLanguage": "ja"})
    if crumbs:
        lds.append(crumbs_ld(crumbs))
    lds += (extra_ld or [])
    ld_html = "\n".join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in lds)
    alt_html = "".join('<link rel="alternate" hreflang="%s" href="%s%s">\n' % (hl, BASE, p) for hl, p in (alternates or {}).items())
    full_title = title if (lang != "ja" or path == "/" or "｜" in title and title.split("｜")[0].endswith("ノート")) else "%s｜%s" % (title, SITE)
    if hero is None:
        hero = hero_sub(path, crumbs, h1, tag, color)
    main = '<div class="page%s">\n%s\n</div>' % (" wide" if wide else "", body) if wrap else body
    page = "\n".join([
        "<!doctype html>", '<html lang="%s">' % lang, "<head>", '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>%s</title>" % esc(full_title),
        '<meta name="description" content="%s">' % esc(desc),
        '<link rel="canonical" href="%s">' % url,
        alt_html + '<meta property="og:type" content="website">',
        '<meta property="og:title" content="%s">' % esc(full_title),
        '<meta property="og:description" content="%s">' % esc(desc),
        '<meta property="og:url" content="%s">' % url,
        '<meta property="og:site_name" content="%s">' % (SITE if lang == "ja" else "Omamori Karte"),
        '<meta property="og:image" content="%s/img/og.png">' % BASE,
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="theme-color" content="#FFFFFF">',
        '<link rel="icon" href="/favicon.svg" type="image/svg+xml">',
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@500;700&display=swap">',
        '<link rel="stylesheet" href="/assets/site.css?v=%s">' % CSS_VER,
        '<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>' % GA,
        "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','%s');</script>" % GA,
        ld_html,
        "</head>",
        '<body style="--accent:%s;--accent-dark:%s;--accent-soft:%s">' % (accent, dark, soft),
        SPRITE,
        '<header class="site-head"><div class="in">',
        "  " + logo(lang=lang),
        nav or '  <nav class="nav" aria-label="メニュー"><a href="/neko/">猫</a><a href="/inu/">犬</a><a href="/kodomo/">子ども</a><a href="/kiroku/">記録のしかた</a><a href="/#apps">アプリ</a></nav>',
        "</div></header>",
        "<main>", hero, main, "</main>",
        foot or footer_html(privacy),
        scripts,
        "</body>", "</html>", ""])
    out = os.path.join(ROOT, path.strip("/").replace("/", os.sep), "index.html") if path != "/" else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    PAGES.append(path)


def row_icon(href):
    if not href:
        return ""
    if href in ICON:
        return badge(*ICON[href])
    slug = href.strip("/")
    if slug in APP_SLUGS:
        return '<img src="/img/app/%s.webp" width="38" height="38" alt="" loading="lazy">' % slug
    if "kokyu" in href or "counter" in href:
        return '<svg viewBox="0 0 40 40" aria-hidden="true"><use href="#ic-counter"/></svg>'
    if "kirokuhyo" in href:
        return '<svg viewBox="0 0 40 40" aria-hidden="true"><use href="#ic-sheet"/></svg>'
    return ""


def rows(items, two=False):
    """items: (名前, href または None, 説明, 準備中の札 または None)"""
    out = ['<ul class="rows%s">' % (" two" if two else "")]
    for name, href, text, soon in items:
        badge = '<span class="soon">%s</span>' % soon if soon else ""
        inner = '<span class="ic">%s</span><span><b>%s%s</b><small>%s</small></span>' % (row_icon(href), name, badge, text)
        out.append('  <li><a class="row" href="%s">%s</a></li>' % (href, inner) if href else '  <li><div class="row">%s</div></li>' % inner)
    out.append("</ul>")
    return "\n".join(out)


def cards(items):
    return '<div class="list">\n%s\n</div>' % rows(items)


def sec(title, hint=None):
    return '<h2 class="h2s">%s</h2>' % title + ('\n<p class="hint">%s</p>' % hint if hint else "")


def faq(qas):
    html = '<div class="faq">\n' + "\n".join("  <details><summary>%s</summary><p>%s</p></details>" % (q, a) for q, a in qas) + "\n</div>"
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in qas]}
    return html, ld


def appcard(text):
    """text: リンクを含む文。実在のアプリを案内する文なら、アイコンとボタンをつける。"""
    m = re.search(r'href="/(%s)/"' % "|".join(APP_SLUGS), text)
    if m and "検討" not in text:
        slug = m.group(1)
        name = next(a["name"] for a in APPS if a["slug"] == slug)
        return ('<div class="appcard"><img src="/img/app/%s.webp" width="68" height="68" alt="" loading="lazy">'
                '<div><p>%s</p><a class="btn" href="/%s/">%sを見る</a></div></div>' % (slug, text, slug, name))
    return '<div class="appcard plain"><p>%s</p></div>' % text


DOCTOR = {"neko": "獣医さん", "inu": "獣医さん", "kodomo": "主治医の先生"}
PET = {"neko": "猫さん", "inu": "わんちゃん"}
ANIMAL = {"neko": "猫", "inu": "犬", "kodomo": "子ども"}


def tools_html():
    def tool(pic, h3, p, neko, inu):
        return ('<div class="tool"><div class="pic">%s</div><h3>%s</h3><p>%s</p>'
                '<div class="links"><a class="btn" href="%s">猫用をひらく</a><a class="btn line" href="%s">犬用をひらく</a></div></div>' % (pic, h3, p, neko, inu))
    return "\n".join([
        '  <div class="tools">',
        tool(PIC_COUNTER, "呼吸数カウンター", "寝ているときの呼吸を30秒タップして数え、1分あたりの回数を出します。夜用の暗い画面つき。", "/neko/kokyusu/", "/inu/kokyusu/"),
        tool(pic_sheet("#FBF1D3", ["日", "量", "場所", "メモ"], [(0, 1, "1"), (1, 1, "150"), (2, 1, "A"), (0, 2, "2"), (0, 3, "3"), (1, 3, "150"), (2, 3, "B"), (0, 4, "4")]),
             "皮下点滴の記録表", "日付・量・刺した場所を1か月分。A4で印刷して、点滴の道具のそばに。", "/neko/jinzo/hika-tenteki-kirokuhyo/", "/inu/jinzo/hika-tenteki-kirokuhyo/"),
        tool(pic_sheet("#E1F1ED", ["日", "朝", "夕", "食べた量"], [(0, 1, "1"), (1, 1, "7:30"), (2, 1, "19:30"), (3, 1, "全部"), (0, 2, "2"), (1, 2, "7:40"), (0, 3, "3"), (0, 4, "4")]),
             "インスリン注射の記録表", "朝夕の時刻・単位・打った場所・食べた量を1か月分。A4で印刷できます。", "/neko/tonyo/insulin-kirokuhyo/", "/inu/tonyo/insulin-kirokuhyo/"),
        "  </div>"])


def apps_html():
    return '  <ul class="apps">\n' + "\n".join(
        '  <li><a href="/%s/"><img src="/img/app/%s.webp" width="72" height="72" alt="" loading="lazy"><b>%s</b><small>%s</small></a></li>'
        % (a["slug"], a["slug"], a["name"], a["category"]) for a in APPS) + "\n  </ul>"


# ---------- トップ ----------
def build_top():
    hero = "\n".join([
        '<div class="hero-top"><div class="in">',
        '  <div class="copy">',
        '    <p class="kicker">病院と病院のあいだの、おうちケア記録</p>',
        "    <h1>おうちの看病を、<br>診察で見せられる記録に。</h1>",
        '    <p class="sub">腎臓病・糖尿病・甲状腺の猫、心臓病の犬、食物アレルギーの子ども。点滴やお薬、体重、呼吸数を毎日つけて、診察でそのまま見せられる、記録アプリと道具です。</p>',
        '    <div class="who3"><a href="#neko">%s猫の記録</a><a href="#inu">%s犬の記録</a><a href="#kodomo">%s子どもの記録</a></div>'
        % (badge("brand", "cat"), badge("brand", "dog"), badge("brand", "sprout")),
        "  </div>",
        '  <div class="phones" aria-hidden="true">',
        '    <div class="phone back"><img src="/img/app/wanshin-1.webp" width="540" height="960" alt=""></div>',
        '    <div class="phone front"><img src="/img/app/nyanjin-1.webp" width="540" height="960" alt=""></div>',
        "    " + badge("jinzo", "cat", "f1") + badge("shinzo", "dog", "f2") + badge("allergy", "sprout", "f3"),
        "  </div>",
        "</div></div>"])

    def group(key, name, note, items):
        return "\n".join([
            '<div class="group" id="%s">' % key,
            '  <a class="gh" href="/%s/">%s%s<small>%s</small></a>' % (key, badge("brand", FACE[key]), name, note),
            rows(items, two=len(items) > 1),
            "</div>"])

    body = "\n".join([
        '<section class="sect k"><div class="in">',
        '  <h2 class="h2">だれの記録を、残しますか</h2>',
        '  <p class="lead">病気ごとに、診察で伝えやすい記録の項目と、使える記録表・アプリをまとめています。</p>',
        group("neko", "猫", "腎臓病・糖尿病・甲状腺", [
            ("猫の腎臓病", "/neko/jinzo/", "皮下点滴・お薬・体重・検査の数値。記録表とアプリ（にゃん腎ノート）", None),
            ("猫の糖尿病", "/neko/tonyo/", "インスリンと血糖値。記録表とアプリ（にゃん糖ノート）", None),
            ("猫の甲状腺機能亢進症", "/neko/kojosen/", "お薬・体重・検査の数値。アプリ（にゃん甲ノート）", None),
            ("猫の呼吸数カウンター", "/neko/kokyusu/", "寝ているときの呼吸を、30秒タップして数えます", None),
        ]),
        group("inu", "犬", "心臓病・腎臓病・糖尿病", [
            ("犬の心臓病", "/inu/shinzo/", "寝ているときの呼吸数・お薬・咳。アプリ（わん心ノート）", None),
            ("犬の腎臓病", "/inu/jinzo/", "皮下点滴・ごはん・体重。印刷できる記録表", None),
            ("犬の糖尿病", "/inu/tonyo/", "インスリンと血糖値。印刷できる記録表", None),
            ("犬の呼吸数カウンター", "/inu/kokyusu/", "寝ているときの呼吸を、30秒タップして数えます", None),
        ]),
        group("kodomo", "子ども", "食物アレルギー", [
            ("子どもの食物アレルギー", "/kodomo/allergy/", "食べたもの・症状・負荷試験。アプリ（アレルギーっ子ノート）", None),
        ]),
        '  <a class="morelink" href="/kiroku/">記録のしかた・道具・アプリを、一覧で見る</a>',
        "</div></section>",

        '<section class="sect" id="tools"><div class="in">',
        '  <h2 class="h2">アプリを入れなくても、すぐ使える道具</h2>',
        '  <p class="lead">登録はいりません。ブラウザでひらいて、そのまま使えます。</p>',
        tools_html(),
        "</div></section>",

        '<section class="sect k" id="apps"><div class="in">',
        '  <h2 class="h2">毎日の記録を、スマートフォンで</h2>',
        '  <p class="lead">記録は無料・広告なし・アカウント登録なし。データは、お使いのスマートフォンの中に保存されます。</p>',
        apps_html(),
        "</div></section>",

        '<section class="sect" id="about"><div class="in">',
        '  <div class="about">',
        '    <div><p class="say">記録は、お守りになる。</p>'
        '<p>診察と診察のあいだの毎日を見ているのは、家族だけです。おまもりカルテは、そのあいだの小さな記録を、診察で伝わる形にして手元に残すための、アプリと道具です。先生でも専門家でもなく、となりに座る人のつもりで作っています。</p></div>',
        '    <dl class="scenes" style="background:var(--kinari);padding:12px;border-radius:24px">',
        "      <div><dt>不安な夜</dt><dd>見返して、昨日までと比べられる。</dd></div>",
        "      <div><dt>診察の日</dt><dd>先生に見せて、短い時間で伝えられる。</dd></div>",
        "      <div><dt>もしもの時</dt><dd>家族や預け先に、そのまま引き継げる。</dd></div>",
        "    </dl>",
        "  </div>",
        '  <h2 class="h2s">やらないこと</h2>',
        '  <ul class="dont">',
        "    <li>診断や、治療・お薬の量の助言はしません。</li>",
        "    <li>数値が良いか悪いかの判定はしません。</li>",
        "    <li>不安をあおる書き方はしません。</li>",
        "    <li>記録のじゃまになる広告は出しません。</li>",
        "  </ul>",
        '  <p class="aside">体調やお薬のことは、かかりつけの先生にご相談ください。</p>',
        "</div></section>",
    ])
    write_page("/", "おまもりカルテ｜猫・犬・子どもの毎日の記録を、診察で見せやすく",
               "腎臓病・糖尿病・甲状腺の猫、心臓病の犬、食物アレルギーの子ども。病院と病院のあいだの毎日を記録するアプリと、印刷できる記録表・呼吸数カウンター。記録は無料・広告なし。",
               None, None, body, hero=hero, wrap=False)


# ---------- 記録のしかた・道具の一覧（内容が増えても探せる入口） ----------
LIB_TAGS = [("neko", "猫"), ("inu", "犬"), ("kodomo", "子ども"), ("jinzo", "腎臓病"), ("tonyo", "糖尿病"), ("kojosen", "甲状腺"),
            ("shinzo", "心臓病"), ("allergy", "食物アレルギー")]
# 「記録のしかた」の読みもの = (題名, href, 説明, タグ)。検索向けの記事を足すときは、ここに1行足す。
LIBRARY = [
    ("猫の腎臓病と、おうちの記録", "/neko/jinzo/", "体重・ごはんと水・お薬と皮下点滴・検査の数値。診察で伝えやすい項目", "neko jinzo"),
    ("猫の糖尿病と、おうちの記録", "/neko/tonyo/", "インスリンの時刻と単位、食べた量、血糖値と測った時刻", "neko tonyo"),
    ("猫の甲状腺機能亢進症と、おうちの記録", "/neko/kojosen/", "朝晩のお薬、体重、T4と腎臓の検査の数値", "neko kojosen"),
    ("犬の心臓病と、おうちの記録", "/inu/shinzo/", "寝ているときの呼吸数・お薬・咳・体重", "inu shinzo"),
    ("犬の腎臓病と、おうちの記録", "/inu/jinzo/", "体重・ごはんと水・お薬と皮下点滴・検査の数値", "inu jinzo"),
    ("犬の糖尿病と、おうちの記録", "/inu/tonyo/", "インスリンの時刻と単位、打った場所、食べた量、血糖値", "inu tonyo"),
    ("子どもの食物アレルギーと、おうちの記録", "/kodomo/allergy/", "食べたもの・症状・負荷試験と自宅での摂取の経過", "kodomo allergy"),
]
LIB_JS = """<script>
(function(){
  var chips=document.querySelectorAll('.chip'), items=document.querySelectorAll('.cards li'), cnt=document.getElementById('cnt');
  function set(t){var n=0;
    items.forEach(function(li){var ok=t==='all'||(' '+li.getAttribute('data-t')+' ').indexOf(' '+t+' ')>=0; li.hidden=!ok; if(ok)n++;});
    chips.forEach(function(c){c.setAttribute('aria-pressed', c.getAttribute('data-t')===t?'true':'false');});
    cnt.textContent=n;}
  chips.forEach(function(c){c.onclick=function(){set(c.getAttribute('data-t'));};});
})();
</script>"""


def build_library():
    names = dict(LIB_TAGS)
    chips = ['<button class="chip" type="button" data-t="all" aria-pressed="true">すべて</button>']
    chips += ['<button class="chip" type="button" data-t="%s" aria-pressed="false">%s</button>' % (k, v) for k, v in LIB_TAGS]
    cards = []
    for title, href, desc, tags in LIBRARY:
        keys = tags.split()
        color = next((k for k in keys if k in COLORS), "brand")
        tagh = "".join("<i>%s</i>" % names[k] for k in keys)
        cards.append('  <li data-t="%s"><a href="%s"><div class="thumb" style="--o-soft:%s">%s</div>'
                     '<div class="tx"><b>%s</b><p>%s</p><span class="tags">%s</span></div></a></li>'
                     % (tags, href, COLORS[color][2], badge(color, FACE[keys[0]]), title, desc, tagh))
    body = "\n".join([
        '<section class="sect" id="yomimono"><div class="in">',
        '  <h2 class="h2">病気ごとの、記録のしかた</h2>',
        '  <p class="lead">何をつけておくと診察で伝えやすいかを、病気ごとにまとめた読みものです。</p>',
        '  <div class="filter" role="group" aria-label="絞り込み" style="margin-top:22px"><span>絞り込み</span>', "\n".join(chips), "  </div>",
        '  <p class="count"><span id="cnt">%d</span>件</p>' % len(LIBRARY),
        '  <ul class="cards">', "\n".join(cards), "  </ul>",
        "</div></section>",
        '<section class="sect k" id="dougu"><div class="in">',
        '  <h2 class="h2">印刷する・ブラウザで使う道具</h2>',
        '  <p class="lead">登録はいりません。記録表はA4で印刷でき、カウンターはこのまま使えます。</p>',
        tools_html(),
        "</div></section>",
        '<section class="sect" id="apps"><div class="in">',
        '  <h2 class="h2">スマートフォンで記録するアプリ</h2>',
        '  <p class="lead">毎日の記録をつけて、グラフや先生に見せるPDFにまとめます。記録は無料・広告なし。</p>',
        apps_html(),
        '  <p class="disclaimer">このサイトは記録のための道具と、記録のしかたの紹介です。診断・治療・お薬の量の判断はしません。体調やお薬のことは、かかりつけの先生にご相談ください。</p>',
        "</div></section>",
    ])
    write_page("/kiroku/", "記録のしかたと道具の一覧｜猫・犬・子どもの持病のおうちケア",
               "腎臓病・糖尿病・甲状腺・心臓病・食物アレルギー。病気ごとの記録のしかた、印刷できる記録表、呼吸数カウンター、記録アプリを、種類ごとに分けてまとめています。",
               "記録のしかたと、使える道具", "読みもの・道具・アプリを、種類ごとに分けてまとめています",
               body, crumbs=[("記録のしかた", "/kiroku/")], scripts=LIB_JS, wrap=False)


# ---------- 動物ごとの入口 ----------
def build_animal_hubs():
    body = "\n".join([
        '<p class=\"intro\">持病のある猫さんと暮らす方へ。おうちでの様子を、診察で伝えやすい形で残すための記録表・道具・アプリをまとめています。</p>',
        sec("病気ごとの記録"),
        cards([
            ("猫の腎臓病", "/neko/jinzo/", "皮下点滴・お薬・体重・ごはん・検査の数値", None),
            ("猫の糖尿病", "/neko/tonyo/", "インスリン・血糖値・食べた量・体重", None),
            ("猫の甲状腺機能亢進症", "/neko/kojosen/", "お薬・体重・T4と腎臓の検査の数値", None),
        ]),
        sec("ブラウザで使える道具"),
        cards([
            ("猫の呼吸数カウンター", "/neko/kokyusu/", "寝ているときの呼吸を30秒タップして数えます", None),
            ("皮下点滴の記録表", "/neko/jinzo/hika-tenteki-kirokuhyo/", "日付・量・刺した場所を1か月分。印刷できます", None),
            ("インスリン注射の記録表", "/neko/tonyo/insulin-kirokuhyo/", "朝夕の時刻・単位・場所・食べた量を1か月分。印刷できます", None),
        ]),
    ])
    write_page("/neko/", "猫の持病とおうちの記録｜腎臓病・糖尿病・甲状腺",
               "腎臓病・糖尿病・甲状腺機能亢進症の猫と暮らす方へ。皮下点滴やインスリンの記録表、呼吸数カウンター、記録アプリをまとめています。記録は無料・広告なし。",
               "猫の持病と、おうちの記録", "腎臓病・糖尿病・甲状腺機能亢進症", body, crumbs=[("猫", "/neko/")])

    body = "\n".join([
        '<p class=\"intro\">持病のあるわんちゃんと暮らす方へ。おうちでの様子を、診察で伝えやすい形で残すための記録表・道具・アプリをまとめています。</p>',
        sec("病気ごとの記録"),
        cards([
            ("犬の心臓病", "/inu/shinzo/", "寝ているときの呼吸数・お薬・咳・体重", None),
            ("犬の腎臓病", "/inu/jinzo/", "皮下点滴・ごはん・体重・検査の数値", "アプリは準備中"),
            ("犬の糖尿病", "/inu/tonyo/", "インスリン・血糖値・食べた量・体重", "アプリは準備中"),
        ]),
        sec("ブラウザで使える道具"),
        cards([
            ("犬の呼吸数カウンター", "/inu/kokyusu/", "寝ているときの呼吸を30秒タップして数えます", None),
            ("皮下点滴の記録表", "/inu/jinzo/hika-tenteki-kirokuhyo/", "日付・量・刺した場所を1か月分。印刷できます", None),
            ("インスリン注射の記録表", "/inu/tonyo/insulin-kirokuhyo/", "朝夕の時刻・単位・場所・食べた量を1か月分。印刷できます", None),
        ]),
    ])
    write_page("/inu/", "犬の持病とおうちの記録｜心臓病・腎臓病・糖尿病",
               "心臓病・腎臓病・糖尿病の犬と暮らす方へ。呼吸数カウンター、皮下点滴やインスリンの記録表、記録アプリをまとめています。記録は無料・広告なし。",
               "犬の持病と、おうちの記録", "心臓病・腎臓病・糖尿病", body, crumbs=[("犬", "/inu/")])

    body = "\n".join([
        '<p class=\"intro\">持病のあるお子さんと暮らす保護者の方へ。毎日の様子を、受診のときに伝えやすい形で残すための記録アプリをまとめています。</p>',
        sec("病気ごとの記録"),
        cards([
            ("子どもの食物アレルギー", "/kodomo/allergy/", "食べたもの・症状・負荷試験・自宅での摂取", None),
        ]),
    ])
    write_page("/kodomo/", "子どもの持病とおうちの記録｜食物アレルギー",
               "食物アレルギーのお子さんと暮らす保護者の方へ。食べたもの・症状・負荷試験の経過を記録して、受診で見せやすくするアプリをまとめています。記録は無料・広告なし。",
               "子どもの持病と、おうちの記録", "食物アレルギー", body, crumbs=[("子ども", "/kodomo/")])


# ---------- 病気ごとの入口 ----------
def disease_hub(path, crumbs, color, title, desc, h1, tag, who, items, tools, app, qas):
    """items: (見出し, 説明)。tools: cards() の形。app: HTMLの文 または None。"""
    doctor = DOCTOR[path.split("/")[1]]
    feats = '<ul class="karte">\n' + "\n".join("  <li><div><b>%s</b><p>%s</p></div></li>" % (a, b) for a, b in items) + "\n</ul>"
    faq_html, faq_ld = faq(qas)
    parts = ['<p class="intro">%s</p>' % who,
             sec("おうちでつけておくと、診察で伝えやすいこと"), feats,
             '<p class="aside">全部をつける必要はありません。どれを優先するかは、%sに聞いてみてください。</p>' % doctor]
    if tools:
        parts += [sec("使える道具"), cards(tools)]
    if app:
        parts += [sec("アプリ"), appcard(app)]
    parts += [sec("よくある質問"), faq_html,
              '<p class="disclaimer">このページは記録のしかたの紹介です。診断・治療・お薬や点滴の量の判断はしません。体調やお薬のことは、かかりつけの%sにご相談ください。</p>' % doctor]
    write_page(path, title, desc, h1, tag, "\n".join(parts), crumbs=crumbs, color=color, extra_ld=[faq_ld])


def build_disease_hubs():
    no_judge = ("数値が良いか悪いかを教えてくれますか？", "いいえ。このサイトとアプリは記録のための道具で、数値の良し悪しや治療の判断はしません。記録を見せて、かかりつけの先生に確認してください。")
    free = ("無料で使えますか？", "記録表とカウンターは無料で、登録なしで使えます。アプリも毎日の記録は無料・広告なしです。")

    # 猫の腎臓病
    disease_hub("/neko/jinzo/", [("猫", "/neko/"), ("腎臓病", "/neko/jinzo/")], "jinzo",
        "猫の腎臓病｜おうちでつける記録と記録表",
        "慢性腎臓病の猫と暮らす方へ。体重・ごはんと水・おしっこ・吐いた回数・お薬と皮下点滴・検査の数値。診察で伝えやすい記録のしかたと、印刷できる皮下点滴の記録表、記録アプリ。",
        "猫の腎臓病と、おうちの記録", "診察と診察のあいだを、見せられる形に",
        "慢性腎臓病（CKD）と言われた猫さんと暮らす方へ。<br>診察で聞かれることが多い項目と、それを残すための記録表・アプリをまとめました。",
        [("体重", "同じ体重計・同じ時間帯で量ると、変化が見やすくなります。"),
         ("ごはんと水", "食べた量は「いつもの何割くらい」でも十分です。水は、気づいた変化をメモしておきます。"),
         ("おしっことうんち", "回数や量がいつもと違うと感じた日に、ひとこと残します。"),
         ("吐いた回数", "いつ・何を吐いたかを、日付と一緒に。"),
         ("お薬と皮下点滴", "飲ませた・飲めなかった、点滴の量と刺した場所。先生の指示どおりにできたかが分かります。"),
         ("血液検査の数値と、検査票そのもの", "検査票は写真で残しておくと、別の病院でもそのまま見せられます。")],
        [("皮下点滴の記録表", "/neko/jinzo/hika-tenteki-kirokuhyo/", "日付・量・刺した場所を1か月分。印刷できます", None)],
        '毎日の記録をワンタップでつけて、検査の数値をグラフにし、先生に見せるPDFにまとめるアプリが <a href="/nyanjin/">にゃん腎ノート</a> です。記録は無料・広告なし。',
        [("毎日ぜんぶ記録しないといけませんか？", "いいえ。続けられる項目だけで大丈夫です。どれを優先するかは、かかりつけの獣医さんに聞いてみてください。"),
         ("皮下点滴の量や回数は、どう決めればいいですか？", "量・回数・刺す場所は、かかりつけの獣医さんの指示に従ってください。このページの記録表は、指示どおりにできたかを残すためのものです。"),
         no_judge, free])

    # 猫の糖尿病
    disease_hub("/neko/tonyo/", [("猫", "/neko/"), ("糖尿病", "/neko/tonyo/")], "tonyo",
        "猫の糖尿病｜インスリンと血糖値の記録、記録表",
        "糖尿病の猫と暮らす方へ。インスリンを打った時刻と単位、食べた量、血糖値と測った時刻。診察で伝えやすい記録のしかたと、印刷できるインスリン注射の記録表、記録アプリ。",
        "猫の糖尿病と、おうちの記録", "インスリンと血糖値を、時刻と一緒に",
        "糖尿病と言われた猫さんと暮らす方へ。<br>毎日の注射と血糖値を、診察で見せやすい形で残すための記録表・アプリをまとめました。",
        [("インスリンを打った時刻と単位", "朝と夕、それぞれ「何時に・何単位」。打てなかった日も、そのまま書いておきます。"),
         ("食べた量", "注射の前後でどのくらい食べたか。「いつもの何割」で十分です。"),
         ("血糖値は、時刻とセットで", "同じ数値でも、測った時刻で意味が変わります。数値だけでなく時刻も残します。"),
         ("体重", "週に1回でも、続けて残すと変化が見えます。"),
         ("いつもと違った様子", "ふらつく、元気がないなど、気づいたことを日付と一緒に。あわてる前に、どうなったら連絡するかを先生に聞いておくと安心です。")],
        [("インスリン注射の記録表", "/neko/tonyo/insulin-kirokuhyo/", "朝夕の時刻・単位・場所・食べた量を1か月分。印刷できます", None)],
        '朝夕のインスリンと血糖値をワンタップで記録し、1日の血糖の流れをグラフにして、先生に見せるPDFにまとめるアプリが <a href="/nyanto/">にゃん糖ノート</a> です。記録は無料・広告なし。',
        [("インスリンの量は、血糖値を見て自分で変えていいですか？", "量の変更は、かならずかかりつけの獣医さんの指示に従ってください。このサイトとアプリは、量の判断をしません。"),
         ("血糖値は毎日測らないといけませんか？", "測る頻度は、かかりつけの獣医さんと決めてください。測った日は、時刻と一緒に残しておくと診察で役立ちます。"),
         no_judge, free])

    # 猫の甲状腺
    disease_hub("/neko/kojosen/", [("猫", "/neko/"), ("甲状腺機能亢進症", "/neko/kojosen/")], "kojosen",
        "猫の甲状腺機能亢進症｜お薬と体重、検査の数値の記録",
        "甲状腺機能亢進症の猫と暮らす方へ。朝晩のお薬、体重、T4と腎臓の検査の数値。診察で伝えやすい記録のしかたと、専用の記録アプリ。",
        "猫の甲状腺機能亢進症と、おうちの記録", "お薬・体重・検査の数値を、1か所に",
        "甲状腺機能亢進症と言われた猫さんと暮らす方へ。<br>毎日のお薬と体重、検査の数値を、診察で見せやすい形で残すための記録のしかたとアプリをまとめました。",
        [("お薬を飲ませた時刻と量", "朝と晩、飲めた・飲めなかった・吐き出した、をそのまま残します。"),
         ("体重", "同じ体重計・同じ時間帯で。増えた・減ったの流れが見えるように続けます。"),
         ("食欲と、よく鳴く・落ち着かないなどの様子", "気づいた日に、ひとことだけ。"),
         ("T4と腎臓の検査の数値", "甲状腺と腎臓の数値は一緒に見ることが多いとされています。検査のたびに両方を並べて残します。")],
        [],
        '甲状腺のお薬と体重を毎日記録し、T4と腎臓の検査の数値を並べて経過を見られる専用アプリが <a href="/nyanko/">にゃん甲ノート</a> です。記録は無料・広告なし。',
        [("お薬の量は、様子を見て変えていいですか？", "量の変更は、かならずかかりつけの獣医さんの指示に従ってください。このサイトとアプリは、量の判断をしません。"),
         ("腎臓病のアプリと、どちらを使えばいいですか？", "甲状腺のお薬と検査を中心に残したい方は、にゃん甲ノートが向いています。皮下点滴の記録が中心なら、にゃん腎ノートをご覧ください。"),
         no_judge, free])

    # 犬の心臓病
    disease_hub("/inu/shinzo/", [("犬", "/inu/"), ("心臓病", "/inu/shinzo/")], "shinzo",
        "犬の心臓病｜呼吸数・お薬・咳の記録",
        "僧帽弁閉鎖不全症などの心臓病の犬と暮らす方へ。寝ているときの呼吸数、お薬、咳、体重。診察で伝えやすい記録のしかたと、呼吸数カウンター、記録アプリ。",
        "犬の心臓病と、おうちの記録", "寝ているときの呼吸数を、毎日ひとつ",
        "僧帽弁閉鎖不全症などの心臓病と言われたわんちゃんと暮らす方へ。<br>おうちで数える呼吸数と、お薬・咳の記録を、診察で見せやすい形で残すための道具とアプリをまとめました。",
        [("寝ているときの呼吸数", "ぐっすり寝ているときに数えます。毎日同じ条件で残すと、変化に気づきやすくなります。"),
         ("お薬", "朝と晩、飲めた・飲めなかった。飲ませ方の工夫も一緒にメモしておくと、家族で引き継げます。"),
         ("咳", "いつ・どのくらい続いたか。動画を撮っておくと、診察で見せられます。"),
         ("体重と食欲", "週に1回でも、続けて残すと流れが見えます。")],
        [("犬の呼吸数カウンター", "/inu/kokyusu/", "寝ているときの呼吸を30秒タップして数えます", None)],
        '暗い画面の夜用モードで呼吸数を数えてそのまま記録し、お薬・咳・体重とあわせて先生に見せるPDFにまとめるアプリが <a href="/wanshin/">わん心ノート</a> です。記録は無料・広告なし。',
        [("呼吸数は、1分間ずっと数えないといけませんか？", "このサイトのカウンターは30秒数えて2倍し、1分あたりの回数を出します。数え方は、かかりつけの獣医さんに教わった方法を優先してください。"),
         ("何回なら大丈夫ですか？", "目安はその子によって違います。かかりつけの獣医さんに「何回を超えたら連絡するか」を確認しておくと安心です。このサイトとアプリは、回数の良し悪しを判断しません。"),
         free])

    # 犬の腎臓病（アプリは未提供。記録表で需要を測る）
    disease_hub("/inu/jinzo/", [("犬", "/inu/"), ("腎臓病", "/inu/jinzo/")], "jinzo",
        "犬の腎臓病｜おうちでつける記録と皮下点滴の記録表",
        "腎臓病の犬と暮らす方へ。体重・ごはんと水・おしっこ・吐いた回数・お薬と皮下点滴・検査の数値。診察で伝えやすい記録のしかたと、印刷できる皮下点滴の記録表。",
        "犬の腎臓病と、おうちの記録", "診察と診察のあいだを、見せられる形に",
        "腎臓病と言われたわんちゃんと暮らす方へ。<br>診察で聞かれることが多い項目と、それを残すための記録表をまとめました。",
        [("体重", "同じ体重計・同じ時間帯で量ると、変化が見やすくなります。"),
         ("ごはんと水", "食べた量は「いつもの何割くらい」でも十分です。食べたもの・食べなかったものも、気づいたら残します。"),
         ("おしっことうんち", "回数や量がいつもと違うと感じた日に、ひとこと残します。"),
         ("吐いた回数", "いつ・何を吐いたかを、日付と一緒に。"),
         ("お薬と皮下点滴", "飲ませた・飲めなかった、点滴の量と刺した場所。先生の指示どおりにできたかが分かります。"),
         ("血液検査の数値と、検査票そのもの", "検査票は写真で残しておくと、別の病院でもそのまま見せられます。")],
        [("皮下点滴の記録表（犬）", "/inu/jinzo/hika-tenteki-kirokuhyo/", "日付・量・刺した場所を1か月分。印刷できます", None)],
        '犬の腎臓病のための専用アプリは、いま準備を検討しています。それまでは、上の記録表を印刷してお使いください。猫の腎臓病には <a href="/nyanjin/">にゃん腎ノート</a> があります。',
        [("皮下点滴の量や回数、刺す場所は、どう決めればいいですか？", "量・回数・刺す場所は、かかりつけの獣医さんの指示に従ってください。このページの記録表は、指示どおりにできたかを残すためのものです。"),
         ("食べていいもの・いけないものを教えてくれますか？", "食事の内容は、かかりつけの獣医さんにご相談ください。このサイトは食事の判断をしません。食べたものを記録して見せると、相談しやすくなります。"),
         no_judge, free])

    # 犬の糖尿病（アプリは未提供）
    disease_hub("/inu/tonyo/", [("犬", "/inu/"), ("糖尿病", "/inu/tonyo/")], "tonyo",
        "犬の糖尿病｜インスリンと血糖値の記録、記録表",
        "糖尿病の犬と暮らす方へ。インスリンを打った時刻と単位、食べた量、血糖値と測った時刻。診察で伝えやすい記録のしかたと、印刷できるインスリン注射の記録表。",
        "犬の糖尿病と、おうちの記録", "インスリンと血糖値を、時刻と一緒に",
        "糖尿病と言われたわんちゃんと暮らす方へ。<br>毎日の注射と血糖値を、診察で見せやすい形で残すための記録表をまとめました。",
        [("インスリンを打った時刻と単位", "朝と夕、それぞれ「何時に・何単位」。打てなかった日も、そのまま書いておきます。"),
         ("注射した場所", "毎回どこに打ったかを残しておくと、同じ場所が続いていないかを自分で確かめられます。打つ場所は獣医さんに教わってください。"),
         ("食べた量", "注射の前後でどのくらい食べたか。「いつもの何割」で十分です。"),
         ("血糖値は、時刻とセットで", "同じ数値でも、測った時刻で意味が変わります。数値だけでなく時刻も残します。"),
         ("水を飲む量・おしっこ・体重", "いつもと違うと感じた日に、ひとこと残します。")],
        [("インスリン注射の記録表（犬）", "/inu/tonyo/insulin-kirokuhyo/", "朝夕の時刻・単位・場所・食べた量を1か月分。印刷できます", None)],
        '犬の糖尿病のための専用アプリは、いま準備を検討しています。それまでは、上の記録表を印刷してお使いください。猫の糖尿病には <a href="/nyanto/">にゃん糖ノート</a> があります。',
        [("インスリンの量は、血糖値を見て自分で変えていいですか？", "量の変更は、かならずかかりつけの獣医さんの指示に従ってください。このサイトは、量の判断をしません。"),
         ("注射はどこに打てばいいですか？", "打つ場所と打ち方は、かかりつけの獣医さんに教わってください。このページの記録表は、打った場所を残して順番を確かめるためのものです。"),
         no_judge, free])

    # 子どもの食物アレルギー
    disease_hub("/kodomo/allergy/", [("子ども", "/kodomo/"), ("食物アレルギー", "/kodomo/allergy/")], "allergy",
        "子どもの食物アレルギー｜食べたもの・症状・負荷試験の記録",
        "食物アレルギーのお子さんと暮らす保護者の方へ。食べたもの、出た症状、負荷試験や自宅での摂取の経過。受診で見せやすい記録のしかたと、記録アプリ。",
        "子どもの食物アレルギーと、おうちの記録", "食べたもの・症状・経過を、1冊に",
        "食物アレルギーのあるお子さんと暮らす保護者の方へ。<br>毎日の食事や症状、負荷試験の経過を、受診のときに見せやすい形で残すための記録のしかたとアプリをまとめました。",
        [("食べたものと量", "はじめて食べたものは、日付と量を残しておきます。"),
         ("出た症状と、出るまでの時間", "どこに・どんな症状が・食べてからどのくらいで出たか。写真があると伝えやすくなります。"),
         ("負荷試験と、医師の指示による自宅での摂取", "いつ・何を・どのくらい食べて、どうだったか。指示された量と一緒に残します。"),
         ("預け先に伝えること", "園や学校、祖父母に伝える内容を、ひとつにまとめておくと引き継ぎやすくなります。")],
        [],
        '食べたもの・症状・負荷試験の経過を1冊にまとめ、受診用の食物日誌PDFや預け先向けの共有カードを作れるアプリが <a href="/arekko/">アレルギーっ子ノート</a> です。記録は無料・広告なし。',
        [("食べていい量を教えてくれますか？", "いいえ。食べる量や進め方は、かならず主治医の先生の指示に従ってください。このサイトとアプリは、量の判断をしません。"),
         ("症状が出たときの対応を教えてくれますか？", "対応は、主治医の先生から事前に指示を受けてください。このサイトとアプリは、記録のための道具です。"),
         free])


# ---------- 記録表（印刷用） ----------
def sheet_page(path, crumbs, color, title, desc, h1, tag, who, head_rows, cols, legend, back, qas):
    ths = "".join("<th>%s</th>" % c for c in cols)
    trs = "\n".join("      <tr><td class=\"d\">%d</td>%s</tr>" % (d, "<td></td>" * len(cols)) for d in range(1, 32))
    head = ("      <tr><th rowspan=\"2\">日</th>" + "".join('<th colspan="%d">%s</th>' % (n, t) for t, n in head_rows) + "</tr>\n      <tr>" + ths + "</tr>") if head_rows else ("      <tr><th>日</th>" + ths + "</tr>")
    faq_html, faq_ld = faq(qas)
    body = "\n".join([
        '<p class="intro noprint">%s</p>' % who,
        '<div class="printbar noprint"><button class="btn" type="button" onclick="window.print()">この記録表を印刷する（A4・1か月分）</button></div>',
        '<div class="sheet">',
        '  <div class="top">名前 <span>&nbsp;</span>　　<span style="min-width:70px">&nbsp;</span> 年 <span style="min-width:50px">&nbsp;</span> 月</div>',
        "  <table>", head, trs, "  </table>",
        '  <p class="legend">%s</p>' % legend,
        "</div>",
        '<div class="noprint">',
        sec("使い方"),
        '<ol class="steps"><li>印刷して、点滴やお薬の道具の近くに置きます。</li><li>終わったら、その日の行に書き込みます。できなかった日は空欄のままで大丈夫です。</li><li>受診のときに、そのまま持っていくか、写真を撮って見せます。</li></ol>',
        sec("アプリとまとめ"),
        appcard(back),
        sec("よくある質問"), faq_html,
        '<p class="disclaimer">この記録表は、記録のための道具です。量・回数・刺す場所の判断はしません。かならず、かかりつけの獣医さんの指示に従ってください。</p>',
        "</div>",
    ])
    write_page(path, title, desc, h1, tag, body, crumbs=crumbs, color=color, extra_ld=[faq_ld])


def build_sheets():
    for a in ("neko", "inu"):
        an, pet = ANIMAL[a], PET[a]
        suffix = "" if a == "neko" else "（犬）"
        app_j = ('スマートフォンで記録して、刺した場所の順番や量をグラフと一緒に残したい方は、<a href="/nyanjin/">にゃん腎ノート</a>（猫の腎臓病の記録アプリ）もあります。<br><a href="/neko/jinzo/">猫の腎臓病の記録のまとめへ</a>'
                 if a == "neko" else
                 '<a href="/inu/jinzo/">犬の腎臓病の記録のまとめへ</a><br>犬の腎臓病のための専用アプリは、いま準備を検討しています。')
        sheet_page("/%s/jinzo/hika-tenteki-kirokuhyo/" % a,
            [(an, "/%s/" % a), ("腎臓病", "/%s/jinzo/" % a), ("皮下点滴の記録表", "/%s/jinzo/hika-tenteki-kirokuhyo/" % a)], "jinzo",
            "%sの皮下点滴の記録表｜量と刺した場所を1か月分（印刷用）" % an,
            "%sの皮下点滴（自宅での輸液）の記録表。日付・時刻・量・刺した場所・様子を1か月分書き込めます。A4で印刷でき、刺した場所の順番を確かめるのに使えます。無料・登録なし。" % an,
            "%sの皮下点滴の記録表" % an, "量と刺した場所を、1か月分",
            "おうちで皮下点滴をしている%sのための記録表です。<br>毎回の量と刺した場所を残しておくと、指示どおりにできたか、同じ場所が続いていないかを自分で確かめられます。" % pet,
            None, ["時刻", "量（mL）", "刺した場所", "した人", "様子・メモ"],
            "刺した場所の書き方（先生に教わった場所を、自分で決めた記号で）: A <span>&nbsp;</span>　B <span>&nbsp;</span>　C <span>&nbsp;</span>　D <span>&nbsp;</span>",
            app_j,
            [("1回の量や回数は、どのくらいですか？", "量と回数は、かかりつけの獣医さんの指示に従ってください。この記録表は、指示された量を書いて残すためのものです。"),
             ("刺す場所は、どこがいいですか？", "刺す場所と刺し方は、かかりつけの獣医さんに教わってください。教わった場所に自分で記号をつけて、順番を記録できます。"),
             ("一人でやっている場合は？", "「した人」の欄は空欄で大丈夫です。家族で交代している場合は、だれがしたかを残しておくと引き継ぎやすくなります。")])

        app_t = ('スマートフォンで記録して、1日の血糖の流れをグラフで見たい方は、<a href="/nyanto/">にゃん糖ノート</a>（猫の糖尿病の記録アプリ）もあります。<br><a href="/neko/tonyo/">猫の糖尿病の記録のまとめへ</a>'
                 if a == "neko" else
                 '<a href="/inu/tonyo/">犬の糖尿病の記録のまとめへ</a><br>犬の糖尿病のための専用アプリは、いま準備を検討しています。')
        sheet_page("/%s/tonyo/insulin-kirokuhyo/" % a,
            [(an, "/%s/" % a), ("糖尿病", "/%s/tonyo/" % a), ("インスリン注射の記録表", "/%s/tonyo/insulin-kirokuhyo/" % a)], "tonyo",
            "%sのインスリン注射の記録表｜朝夕の時刻・単位・場所を1か月分（印刷用）" % an,
            "%sのインスリン注射の記録表。朝と夕の時刻・単位・打った場所・食べた量と、血糖値のメモを1か月分書き込めます。A4で印刷できます。無料・登録なし。" % an,
            "%sのインスリン注射の記録表" % an, "朝夕の時刻・単位・場所を、1か月分",
            "おうちでインスリンを打っている%sのための記録表です。<br>毎回の時刻・単位・打った場所を残しておくと、打ち忘れや二重打ちに気づきやすくなり、診察でもそのまま見せられます。" % pet,
            [("朝", 4), ("夕", 4), ("", 1)],
            ["時刻", "単位", "場所", "食べた量", "時刻", "単位", "場所", "食べた量", "血糖値・メモ"],
            "打った場所の書き方（先生に教わった場所を、自分で決めた記号で）: A <span>&nbsp;</span>　B <span>&nbsp;</span>　C <span>&nbsp;</span>　D <span>&nbsp;</span>　／　食べた量は「全部・半分・少し・食べない」など",
            app_t,
            [("インスリンの単位は、どう決めますか？", "単位は、かかりつけの獣医さんの指示に従ってください。この記録表は、指示された単位を書いて残すためのものです。"),
             ("打つ場所は、どこがいいですか？", "打つ場所と打ち方は、かかりつけの獣医さんに教わってください。教わった場所に自分で記号をつけて、順番を記録できます。"),
             ("食べなかったときは、どうすればいいですか？", "食べないときの対応は、あらかじめかかりつけの獣医さんに確認しておいてください。この記録表には、食べた量をそのまま書いておきます。")])


# ---------- 呼吸数カウンター ----------
COUNTER_T = {
    "ja": dict(count="タップした回数", time="残り秒", tap="呼吸1回ごとにタップ", start="はじめる（30秒）", reset="やりなおす", dark="画面を暗くする（夜用）",
               how=["ぐっすり寝ているときに数えます（起きている・興奮しているときは避けます）。", "胸やお腹が<strong>上がって下がる</strong>のを1回と数えます。",
                    "「はじめる」を押して、呼吸1回ごとに大きなボタンをタップします。30秒で止まり、2倍して1分あたりの回数を出します。"],
               note="どのくらいが目安かは、その子によって違います。かかりつけの獣医さんに確認しておくと安心です。このページは数えるための道具で、診断はしません。記録はこのページには保存されません。",
               keep="記録を続けたいとき", faq="よくある質問", done="30秒で <strong>{n}回</strong>。1分あたり <strong>{m}回</strong> です。", cur="JPY"),
    "en": dict(count="Taps", time="Seconds left", tap="Tap once per breath", start="Start (30 sec)", reset="Reset", dark="Dim the screen (night mode)",
               how=["Count while your pet is sound asleep (not while awake or excited).", "One <strong>rise and fall</strong> of the chest or belly is one breath.",
                    "Press Start and tap the big button for each breath. It stops at 30 seconds and doubles the count for breaths per minute."],
               note="What's normal varies from pet to pet — ask your veterinarian what to watch for. This page is a counting tool and does not diagnose. Nothing is saved on this page.",
               keep="Keeping a daily log", faq="FAQ", done="<strong>{n}</strong> breaths in 30 seconds — <strong>{m}</strong> breaths per minute.", cur="USD"),
}


def counter_page(path, title, desc, h1, tag, crumbs, how_title, app, qas, extra="", alternates=None, lang="ja", **kw):
    t = COUNTER_T[lang]
    parts = [
        '<div class="panel">',
        '  <div class="nums">',
        '    <div class="num"><b id="count">0</b><span>%s</span></div>' % t["count"],
        '    <div class="num"><b id="time">30</b><span>%s</span></div>' % t["time"],
        "  </div>",
        '  <button id="tap" type="button" disabled>%s</button>' % t["tap"],
        '  <div class="btns"><button id="start" class="btn" type="button">%s</button><button id="reset" class="btn line" type="button" hidden>%s</button></div>' % (t["start"], t["reset"]),
        '  <p id="result" hidden></p>',
        '  <button id="dark" class="dark" type="button">%s</button>' % t["dark"],
        "</div>",
        extra,
        sec(how_title),
        '<ol class="steps">%s</ol>' % "".join("<li>%s</li>" % x for x in t["how"]),
        '<p class="aside">%s</p>' % t["note"],
        sec(t["keep"]),
        appcard(app),
    ]
    lds = [{"@context": "https://schema.org", "@type": "WebApplication", "name": h1, "url": BASE + path,
            "applicationCategory": "HealthApplication", "operatingSystem": "Any", "browserRequirements": "Requires JavaScript",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": t["cur"]}, "inLanguage": lang, "publisher": ORG, "dateModified": TODAY}]
    if qas:
        faq_html, faq_ld = faq(qas)
        parts += [sec(t["faq"]), faq_html]
        lds.append(faq_ld)
    msg = '<script>var MSG=%s;</script>' % json.dumps({"done": t["done"]}, ensure_ascii=False)
    write_page(path, title, desc, h1, tag, "\n".join(p for p in parts if p), crumbs=crumbs, color="shinzo",
               extra_ld=lds, scripts=msg + COUNTER_JS, alternates=alternates, lang=lang, **kw)


def build_counters():
    qas = [("何回なら大丈夫ですか？", "目安はその子によって違います。かかりつけの獣医さんに確認してください。このページは数えるための道具で、回数の良し悪しは判断しません。"),
           ("起きているときに数えてもいいですか？", "ぐっすり寝ているときに数えます。起きているときや動いたあとは、回数が変わりやすくなります。"),
           ("数えた回数は保存されますか？", "このページには保存されません。日付と一緒にメモしておくか、記録アプリをお使いください。")]
    app_dog = '毎日の回数を記録してグラフで見たいときは、犬の心臓病の記録アプリ <a href="/wanshin/">わん心ノート</a> を。暗い画面の夜用モードで数えて、そのまま記録できます。'
    for a in ("neko", "inu"):
        an, pet = ANIMAL[a], PET[a]
        app = (app_dog + '<br><a href="/inu/shinzo/">犬の心臓病の記録のまとめへ</a>'
               if a == "inu" else
               '猫の呼吸数を毎日記録できる専用アプリは、いま準備を検討しています。それまでは、数えた回数を日付と一緒にメモしておくと、診察で見せられます。<br><a href="/neko/">猫の持病と、おうちの記録へ</a>')
        counter_page("/%s/kokyusu/" % a,
            "%sの呼吸数カウンター｜寝ているときの呼吸を30秒で数える" % an,
            "寝ている%sの呼吸数を、ブラウザで30秒タップして数えるカウンター。1分あたりの回数を自動で計算します。数え方の手順つき。アプリのインストールは不要・無料です。" % an,
            "%sの呼吸数カウンター" % an, "寝ている%sの呼吸を、30秒タップして数えます。" % pet,
            [(an, "/%s/" % a), ("呼吸数カウンター", "/%s/kokyusu/" % a)], "%sの呼吸数の数え方" % an, app, qas)
    # 犬猫共通（以前からあるURL。英語版と対になっている）
    counter_page("/tools/kokyu-counter/",
        "呼吸数カウンター｜犬猫の寝ているときの呼吸を30秒で数える",
        "寝ている犬や猫の呼吸数を、ブラウザで30秒タップして数えるカウンター。1分あたりの回数を自動で計算します。アプリのインストールは不要です。",
        "呼吸数カウンター", "寝ているわんちゃん・猫さんの呼吸を、30秒タップして数えます。",
        [("呼吸数カウンター", "/tools/kokyu-counter/")], "数え方", app_dog, None,
        extra='<p class="aside">猫と犬で分けたページもあります: <a href="/neko/kokyusu/">猫の呼吸数カウンター</a>／<a href="/inu/kokyusu/">犬の呼吸数カウンター</a>　<a href="/tools/breathing-counter/" lang="en">English</a></p>',
        alternates={"ja": "/tools/kokyu-counter/", "en": "/tools/breathing-counter/", "x-default": "/tools/kokyu-counter/"})


# ---------- 英語のページ ----------
def en_nav(ja_href):
    return '  <nav class="nav" aria-label="Language"><a href="%s" lang="ja">日本語</a></nav>' % ja_href


def hero_en(color, face, inner):
    return "\n".join(['<div class="hero-sub"><div class="in">', '  <div class="copy">', inner, "  </div>",
                      "  " + badge(color, face, cls="big"), "</div></div>"])


def build_en():
    alts = {"en": "/tools/breathing-counter/", "ja": "/tools/kokyu-counter/", "x-default": "/tools/kokyu-counter/"}
    counter_page("/tools/breathing-counter/",
        "Breathing Rate Counter — count your sleeping pet's breaths in 30 seconds",
        "A free in-browser counter for your sleeping dog's or cat's breathing rate. Tap once per breath for 30 seconds and it works out breaths per minute. Nothing to install.",
        "Breathing Rate Counter", "Count your sleeping dog's or cat's breaths with 30 seconds of tapping.",
        None, "How to count",
        'To log the count every day and see it charted, try <a href="/heart-notes/">Heart Notes for Dogs</a> — count in a dark night mode and save it in one tap.',
        None, alternates=alts, lang="en", nav=en_nav("/tools/kokyu-counter/"),
        foot=footer_en("made in Japan.", []),
        hero=hero_en("shinzo", "dog", '    <h1>Breathing Rate Counter</h1>\n    <p class="tag">Count your sleeping dog\'s or cat\'s breaths with 30 seconds of tapping.</p>'))
    for a in EN_APPS:
        slug, name, ja = a["slug"], a["name"], a["ja"]
        path = "/%s/" % slug
        face = "dog" if ja == "wanshin" else "cat"
        store_ios = "https://apps.apple.com/app/id%s?ct=site-%s" % (a["ios"], slug)
        store_play = play(a["pkg"], slug) + "&hl=en"
        ld = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": name, "operatingSystem": "iOS, Android",
              "applicationCategory": "HealthApplication", "description": a["desc"], "url": BASE + path, "inLanguage": "en",
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
              "installUrl": ["https://apps.apple.com/app/id%s" % a["ios"], "https://play.google.com/store/apps/details?id=%s" % a["pkg"]],
              "publisher": ORG, "dateModified": TODAY}
        hero = hero_en(a["color"], face, "\n".join([
            '    <img class="icon" src="/img/app/%s.webp" width="76" height="76" alt="">' % ja,
            "    <h1>%s</h1>" % esc(name),
            '    <p class="tag">%s</p>' % esc(a["tag"]),
            '    <div class="ctas"><a class="btn" href="%s">Download on the App Store</a><a class="btn line" href="%s">Get it on Google Play</a></div>' % (store_ios, esc(store_play)),
            '    <p class="note">Logging is free. No ads. No account needed.</p>']))
        feats = '<ul class="feats">\n' + "\n".join("  <li><h3>%s</h3><p>%s</p></li>" % (esc(h), esc(p)) for h, p in a["feats"]) + "\n</ul>"
        more = []
        if ja == "wanshin":
            more.append('<a class="btn line" href="/tools/breathing-counter/">Breathing Rate Counter</a>')
        if slug == "kidney-notes":
            more.append('<a class="btn line" href="/kidney-notes/for-vets.html">For veterinarians</a>')
        more.append('<a class="btn line" href="/%s/" lang="ja">日本語</a>' % ja)
        disc = a["disc"] or ("%s is a record-keeping tool. It does not diagnose, treat or give veterinary advice. "
                             "Please talk to your veterinarian about your pet's health and medication." % name.split(" for ")[0])
        body = "\n".join([
            sec("What it does"), feats,
            sec("Free and Premium"),
            '<div class="appcard plain"><p>%s</p></div>' % a["free_html"],
            sec("See also"),
            '<div class="more">%s</div>' % "".join(more),
            '<p class="disclaimer">%s</p>' % disc,
        ])
        links = [("Support", a["support"]), ("Privacy Policy", "./privacy.html")]
        write_page(path, a["title"], a["desc"], None, None, body, color=a["color"], extra_ld=[ld], hero=hero, lang="en",
                   alternates={"en": path, "ja": "/%s/" % ja, "x-default": "/%s/" % ja},
                   nav=en_nav("/%s/" % ja), foot=footer_en(a["made"], links))


# ---------- アプリのページ ----------
def apple(app_id, page):
    return "https://apps.apple.com/jp/app/id%s?ct=site-%s" % (app_id, page)


def play(pkg, page):
    return "https://play.google.com/store/apps/details?id=%s&referrer=utm_source%%3Dsite%%26utm_medium%%3D%s" % (pkg, page)


def shot_size(slug, i):
    from PIL import Image
    with Image.open(os.path.join(ROOT, "img", "app", "%s-%d.webp" % (slug, i))) as im:
        return im.size


def build_apps():
    for a in APPS:
        slug, name = a["slug"], a["name"]
        color, (an, ahref), hub, hub_name, nshots = APP_META[slug]
        path = "/%s/" % slug
        alts = {"ja": path}
        if a["en"]:
            alts["en"] = "/%s/" % a["en"]
        alts["x-default"] = path
        faq_html, faq_ld = faq([(esc(q), esc(x)) for q, x in a["faq"]])
        faq_ld["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": x}} for q, x in a["faq"]]
        lds = [{"@context": "https://schema.org", "@type": "SoftwareApplication", "name": name, "operatingSystem": "iOS, Android",
                "applicationCategory": "HealthApplication", "description": a["desc"], "url": BASE + path, "inLanguage": "ja",
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"},
                "installUrl": ["https://apps.apple.com/jp/app/id%s" % a["ios"], "https://play.google.com/store/apps/details?id=%s" % a["pkg"]],
                "publisher": ORG, "dateModified": TODAY},
               faq_ld, dict({"@context": "https://schema.org"}, **ORG)]
        crumbs = [(an, ahref), (hub_name, hub), (name, path)]
        w1, h1px = shot_size(slug, 1)
        hero = "\n".join([
            '<div class="hero-app"><div class="in">',
            '  <div class="copy">',
            "    " + crumbs_html(crumbs),
            '    <img class="icon" src="/img/app/%s.webp" width="84" height="84" alt="">' % slug,
            "    <h1>%s</h1>" % esc(name),
            '    <p class="tag">%sの記録アプリ</p>' % esc(a["category"]),
            '    <div class="ctas"><a class="btn" href="%s">App Storeで見る</a><a class="btn line" href="%s">Google Playで見る</a></div>'
            % (apple(a["ios"], slug), esc(play(a["pkg"], slug))),
            '    <p class="note">記録は無料・広告なし・アカウント登録なし</p>',
            "  </div>",
            '  <div class="peek"><img src="/img/app/%s-1.webp" width="%d" height="%d" alt="%sの画面"></div>' % (slug, w1, h1px, esc(name)),
            "</div></div>"])
        feats = '<ul class="feats">\n' + "\n".join("  <li><h3>%s</h3><p>%s</p></li>" % (esc(h), esc(p)) for h, p in a["feats"]) + "\n</ul>"
        shots = []
        for i in range(1, nshots + 1):
            w, h = shot_size(slug, i)
            shots.append('  <img src="/img/app/%s-%d.webp" width="%d" height="%d" alt="%sの画面 %d" loading="lazy">' % (slug, i, w, h, esc(name), i))
        more = ['<a class="btn line" href="%s">%sの%sの記録のまとめ</a>' % (hub, an, hub_name)]
        if a.get("tool"):
            more.append('<a class="btn line" href="%s">%s</a>' % (a["tool"][0], esc(a["tool"][1])))
        if a["en"]:
            more.append('<a class="btn line" href="/%s/" lang="en">English</a>' % a["en"])
        doctor = "主治医" if slug == "arekko" else "かかりつけの獣医さん"
        body = "\n".join([
            sec("どんな方に"),
            '<p class="intro">%s<br>%s</p>' % (esc(a["lead"]), esc(a["who"])),
            sec("できること"), feats,
            sec("画面"),
            '<div class="shots" tabindex="0" role="group" aria-label="%sの画面">' % esc(name), "\n".join(shots), "</div>",
            sec("無料とプレミアム"),
            '<div class="plan2">',
            '  <div class="free"><b>無料</b><p>%s</p></div>' % esc(a["free"]),
            "  <div><b>プレミアム<small>任意の定期購入</small></b><ul>%s</ul></div>" % "".join("<li>%s</li>" % esc(x) for x in a["premium"]),
            "</div>",
            '<p class="aside">データはお使いのスマートフォンの中に保存されます。</p>',
            sec("よくある質問"), faq_html,
            sec("あわせて見る"),
            '<div class="more">%s</div>' % "".join(more),
            '<p class="disclaimer">%sは記録のための道具です。診断・治療・お薬の量の判断はしません。体調やお薬のことは、%sにご相談ください。</p>' % (esc(name), doctor),
        ])
        write_page(path, a["title"], a["desc"], None, None, body, crumbs=crumbs, color=color, extra_ld=lds, hero=hero,
                   alternates=alts, privacy="%s/pocket-tools-jp/%s/privacy.html" % (BASE, a["repo"]))


# ---------- 共通ファイル ----------
def write_assets():
    global CSS_VER
    css = open(os.path.join(ROOT, "_build", "site.css"), encoding="utf-8").read()
    CSS_VER = hashlib.md5(css.encode("utf-8")).hexdigest()[:8]
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    open(os.path.join(ROOT, "assets", "site.css"), "w", encoding="utf-8", newline="\n").write(css)
    fav = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#F4A259"/>'
           '<path d="M32 13C27 4 18 7 22 13C24.500 16.500 30 15.500 32 13C34 15.500 39.500 16.500 42 13C46 7 37 4 32 13Z" fill="none" stroke="#fff" stroke-width="2.600" stroke-linejoin="round"/>'
           '<path d="M24 19H40L48 27V52Q48 56 44 56H20Q16 56 16 52V27Z" fill="#fff"/>'
           '<path d="M24 33H40M24 40H40M24 47H34" fill="none" stroke="#D9772B" stroke-width="3" stroke-linecap="round"/></svg>')
    open(os.path.join(ROOT, "favicon.svg"), "w", encoding="utf-8", newline="\n").write(fav.replace(".500", ".5").replace(".600", ".6") + "\n")


def write_sitemap_and_llms():
    keep = ["/kidney-notes/for-vets.html", "/kidney-notes/privacy.html", "/heart-notes/privacy.html", "/heart-notes/support.html",
            "/diabetes-notes/privacy.html", "/diabetes-notes/support.html"]
    new = ["/"] + sorted(p for p in PAGES if p != "/")
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in new:
        lines.append("  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>" % (BASE, p, TODAY))
    for p in keep:
        lines.append("  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>" % (BASE, p, EN_LASTMOD))
    lines.append("</urlset>")
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    lp = os.path.join(ROOT, "llms.txt")
    t = open(lp, encoding="utf-8").read()
    t = re.sub(r"最終更新 \d{4}-\d{2}-\d{2}", "最終更新 " + TODAY, t)
    open(lp, "w", encoding="utf-8", newline="\n").write(t)


EN_LASTMOD = "2026-11-18"

if __name__ == "__main__":
    write_assets()
    build_top()
    build_animal_hubs()
    build_disease_hubs()
    build_sheets()
    build_counters()
    build_apps()
    build_library()
    build_en()
    write_sitemap_and_llms()
    print("作ったページ: %d（CSS %s）" % (len(PAGES), CSS_VER))
    for p in PAGES:
        print(" ", p)
