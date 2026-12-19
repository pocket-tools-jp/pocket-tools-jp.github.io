# -*- coding: utf-8 -*-
"""おまもりカルテのサイトを作る（トップ・猫/犬/子どもの入口・病気ごとのまとめ・記録表・呼吸数カウンター・アプリ5本）。

使い方: python -I -X utf8 _build/build.py   （リポジトリの直下で実行）
- このフォルダ（_build）は先頭が「_」なので GitHub Pages では公開されない。
- 見た目は _build/site.css が正。実行すると /assets/site.css に書き出す。
- アプリのページの中身は _build/apps_data.py が正。
- 英語のアプリページ3本と英語のカウンターもここで作る（中身は apps_data.py の EN_APPS）。
- 英語のプライバシー・サポート・獣医さん向け資料は作らない（手書きのまま）。
"""
import datetime, hashlib, html as _html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apps_data import APPS, EN_APPS  # noqa: E402
import photos  # noqa: E402

BASE = "https://omamorikarte.com"
SITE = "おまもりカルテ"
OPERATOR = "おまもりカルテ"
ORG = {"@type": "Organization", "name": OPERATOR, "alternateName": "Omamori Karte", "url": BASE + "/"}
TODAY = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d")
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
    "/inu/geri/": ("brand", "dog"), "/neko/geri/": ("brand", "cat"), "/neko/benpi/": ("jinzo", "cat"), "/neko/kaze/": ("tonyo", "cat"), "/neko/konaien/": ("kojosen", "cat"), "/neko/aids-hakketsubyo/": ("shinzo", "cat"), "/inu/ninchisho/": ("kojosen", "dog"),
    "/neko/haku/": ("brand", "cat"), "/inu/haku/": ("brand", "dog"),
    "/inu/cushing/": ("brand", "dog"), "/inu/suien/": ("tonyo", "dog"), "/inu/kikankyodatsu/": ("shinzo", "dog"), "/inu/bokoen/": ("jinzo", "dog"), "/inu/kojosen/": ("kojosen", "dog"), "/inu/addison/": ("brand", "dog"), "/neko/bokoen/": ("jinzo", "cat"),
    "/neko/shinzo/": ("shinzo", "cat"), "/inu/tenkan/": ("kojosen", "dog"),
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
<symbol id="ic-calc" viewBox="0 0 40 40">
<rect x="9" y="4" width="22" height="32" rx="4" style="fill:#FFF3DD;stroke:#4A3F35;stroke-width:2.4"/>
<rect x="13" y="8" width="14" height="7" rx="1.5" style="fill:#fff;stroke:#4A3F35;stroke-width:1.6"/>
<g style="fill:#4A3F35;fill-opacity:.6"><circle cx="15" cy="21" r="1.7"/><circle cx="20" cy="21" r="1.7"/><circle cx="25" cy="21" r="1.7"/><circle cx="15" cy="26" r="1.7"/><circle cx="20" cy="26" r="1.7"/><circle cx="25" cy="26" r="1.7"/><circle cx="15" cy="31" r="1.7"/><circle cx="20" cy="31" r="1.7"/></g>
<circle cx="25" cy="31" r="1.9" style="fill:#E9A04B"/>
</symbol>
<symbol id="ic-scale" viewBox="0 0 40 40">
<rect x="5" y="12" width="30" height="23" rx="7" style="fill:#E6F0E8;stroke:#4A3F35;stroke-width:2.4"/>
<path d="M12 23A8 8 0 0 1 28 23" style="fill:none;stroke:#4A3F35;stroke-width:2"/>
<path d="M20 23L24.5 17.5" style="fill:none;stroke:#E37465;stroke-width:2.6;stroke-linecap:round"/>
<circle cx="20" cy="23" r="1.8" style="fill:#4A3F35"/>
</symbol>
<symbol id="ic-pill" viewBox="0 0 40 40">
<g transform="rotate(-40 20 20)"><rect x="6" y="14" width="28" height="12" rx="6" style="fill:#fff;stroke:#4A3F35;stroke-width:2.4"/>
<path d="M20 15.2H12A4.8 4.8 0 0 0 12 24.8H20Z" style="fill:#F5C9C1"/><path d="M20 14V26" style="stroke:#4A3F35;stroke-width:2"/></g>
</symbol>
<symbol id="ic-egg" viewBox="0 0 40 40">
<path d="M20 5C13.5 5 9 15.5 9 23A11 11 0 0 0 31 23C31 15.5 26.5 5 20 5Z" style="fill:#FFF6E2;stroke:#4A3F35;stroke-width:2.4"/>
<circle cx="20" cy="24" r="5.2" style="fill:#F4C14F"/>
</symbol>
<symbol id="ic-drop" viewBox="0 0 40 40">
<path d="M20 5C20 5 9 18 9 25A11 11 0 0 0 31 25C31 18 20 5 20 5Z" style="fill:#FBF1D3;stroke:#4A3F35;stroke-width:2.4;stroke-linejoin:round"/>
<path d="M14.5 26A5.5 5.5 0 0 0 19 31" style="fill:none;stroke:#F5BE3D;stroke-width:2.6;stroke-linecap:round"/>
</symbol>
<symbol id="ic-temp" viewBox="0 0 40 40">
<path d="M16 8A4 4 0 0 1 24 8V22.5A8 8 0 1 1 16 22.5Z" style="fill:#fff;stroke:#4A3F35;stroke-width:2.4"/>
<circle cx="20" cy="29" r="4.4" style="fill:#E37465"/><path d="M20 28V15" style="stroke:#E37465;stroke-width:3;stroke-linecap:round"/>
</symbol>
<symbol id="ic-heart" viewBox="0 0 40 40">
<path d="M20 34C9 26 5 20 5 14A7.5 7.5 0 0 1 20 12A7.5 7.5 0 0 1 35 14C35 20 31 26 20 34Z" style="fill:#FBE6E2;stroke:#4A3F35;stroke-width:2.4;stroke-linejoin:round"/>
<path d="M9 20H15L18 15L22 25L25 20H31" style="fill:none;stroke:#E37465;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round"/>
</symbol>
<symbol id="ic-bowl" viewBox="0 0 40 40">
<path d="M6 19H34A14 13 0 0 1 6 19Z" style="fill:#FDE7DF;stroke:#4A3F35;stroke-width:2.4;stroke-linejoin:round"/>
<path d="M14 33H26" style="stroke:#4A3F35;stroke-width:2.4;stroke-linecap:round"/>
<path d="M24 16L32 5" style="stroke:#4A3F35;stroke-width:2.4;stroke-linecap:round"/><ellipse cx="22.5" cy="17" rx="3.4" ry="2" style="fill:#fff;stroke:#4A3F35;stroke-width:2"/>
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
  var DUR=MSG.dur||30, MUL=MSG.mul||2, n=0, left=DUR, t=null, run=false;
  var $=function(id){return document.getElementById(id)};
  var tap=$('tap'), cnt=$('count'), tm=$('time'), res=$('result'), st=$('start'), rs=$('reset');
  function show(){cnt.textContent=n; tm.textContent=left;}
  function end(){clearInterval(t); run=false; tap.disabled=true; tap.classList.remove('on');
    res.innerHTML=MSG.done.replace('{n}',n).replace('{m}',n*MUL); res.hidden=false; st.hidden=true; rs.hidden=false;}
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
    ("猫", [("腎臓病", "/neko/jinzo/"), ("糖尿病", "/neko/tonyo/"), ("甲状腺機能亢進症", "/neko/kojosen/"), ("心臓病", "/neko/shinzo/"), ("呼吸数カウンター", "/neko/kokyusu/")]),
    ("犬", [("心臓病", "/inu/shinzo/"), ("腎臓病", "/inu/jinzo/"), ("糖尿病", "/inu/tonyo/"), ("てんかん", "/inu/tenkan/"), ("呼吸数カウンター", "/inu/kokyusu/")]),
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


# 最初に公開した日（Article の datePublished）。新しいページを足したら、ここに1行足す。
PUBLISHED = {
    "/neko/kokyusu/": "2026-11-30", "/inu/kokyusu/": "2026-11-30",
    "/neko/jinzo/hika-tenteki-kirokuhyo/": "2026-11-30", "/inu/jinzo/hika-tenteki-kirokuhyo/": "2026-11-30",
    "/neko/tonyo/insulin-kirokuhyo/": "2026-11-30", "/inu/tonyo/insulin-kirokuhyo/": "2026-11-30",
    "/neko/kokyusu/kirokuhyo/": "2026-12-03", "/inu/kokyusu/kirokuhyo/": "2026-12-03", "/neko/kusuri/": "2026-12-03",
    "/neko/bcs/": "2026-12-03", "/inu/bcs/": "2026-12-03", "/neko/insuiryo/": "2026-12-03", "/inu/insuiryo/": "2026-12-03",
    "/inu/nenrei/": "2026-12-04", "/neko/nenrei/": "2026-12-04", "/neko/calorie/": "2026-12-04", "/inu/calorie/": "2026-12-04",
    "/kodomo/rinyushoku/check/": "2026-12-04", "/kodomo/rinyushoku/tamago/": "2026-12-04", "/neko/taiju/": "2026-12-04", "/inu/taiju/": "2026-12-04",
    "/neko/jinzo/kensachi/": "2026-12-07", "/neko/jinzo/hika-tenteki-qa/": "2026-12-07", "/kodomo/allergy/hinmoku/": "2026-12-07",
    "/kodomo/rinyushoku/calendar/": "2026-12-07", "/kodomo/allergy/hannou/": "2026-12-07",
    "/inu/kusuri/": "2026-12-07", "/inu/tenkan-kirokuhyo/": "2026-12-07", "/neko/tenkan-kirokuhyo/": "2026-12-09",
    "/neko/taion/": "2026-12-19", "/inu/taion/": "2026-12-19", "/neko/oshikko/": "2026-12-19", "/inu/oshikko/": "2026-12-19",
    "/inu/geri/": "2026-12-20", "/neko/geri/": "2026-12-20", "/neko/benpi/": "2026-12-20", "/neko/kaze/": "2026-12-20", "/neko/konaien/": "2026-12-20", "/neko/aids-hakketsubyo/": "2026-12-20", "/inu/ninchisho/": "2026-12-20",
    "/neko/haku/": "2026-12-20", "/inu/haku/": "2026-12-20",
    "/inu/cushing/": "2026-12-20", "/inu/suien/": "2026-12-20", "/inu/kikankyodatsu/": "2026-12-20", "/inu/bokoen/": "2026-12-20", "/inu/kojosen/": "2026-12-20", "/inu/addison/": "2026-12-20", "/neko/bokoen/": "2026-12-20",
    "/neko/shinzo/": "2026-12-20", "/inu/tenkan/": "2026-12-20", "/inu/jinzo/gohan-kirokuhyo/": "2026-12-20",
    "/neko/shinpakusu/": "2026-12-19", "/inu/shinpakusu/": "2026-12-19", "/inu/shinzo/seki-kirokuhyo/": "2026-12-19", "/neko/jinzo/gohan-kirokuhyo/": "2026-12-19",
}
LASTMOD_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lastmod.json")
try:
    LASTMOD = json.load(open(LASTMOD_FILE, encoding="utf-8"))
except Exception:
    LASTMOD = {}
NEW_LASTMOD = {}


def page_date(path):
    """そのページの中身が最後に変わった日（前回のビルドの記録。なければ今日）。"""
    return LASTMOD.get(path, {}).get("date", TODAY)


def note_lastmod(path, page):
    """日付とCSSの版を除いた中身のハッシュが変わったときだけ、更新日を今日にする。"""
    core = re.sub(r"\d{4}-\d{2}-\d{2}|site\.css\?v=\w+", "", page)
    h = hashlib.md5(core.encode("utf-8")).hexdigest()[:12]
    old = LASTMOD.get(path)
    NEW_LASTMOD[path] = old if (old and old.get("hash") == h) else {"hash": h, "date": TODAY}


def add_toc(body):
    """h2 に id をつけて、最初の h2 の前に目次を入れる（h2 が4つ以上のとき）。"""
    heads = []

    def put(m):
        heads.append(m.group(1))
        return '<h2 class="h2s" id="s%d">%s</h2>' % (len(heads), m.group(1))
    body = re.sub(r'<h2 class="h2s">(.*?)</h2>', put, body)
    if len(heads) < 4:
        return body
    toc = ('<nav class="toc noprint" aria-label="このページの目次"><b>このページの目次</b><ol>%s</ol></nav>\n'
           % "".join('<li><a href="#s%d">%s</a></li>' % (i, t) for i, t in enumerate(heads, start=1)))
    i = body.index('<h2 class="h2s" id="s1">')
    return body[:i] + toc + body[i:]


# 関連リンク: 同じ動物の道具・読みもの = (名前, href, 説明)
RELATED = {
    "neko": [("猫の呼吸数カウンター", "/neko/kokyusu/", "寝ているときの呼吸を30秒タップして数えます"),
             ("猫の呼吸数の記録表", "/neko/kokyusu/kirokuhyo/", "呼吸数を1か月分。印刷できます"),
             ("猫の皮下点滴の記録表", "/neko/jinzo/hika-tenteki-kirokuhyo/", "量と刺した場所を1か月分。印刷できます"),
             ("猫の皮下点滴の困りごとQ&amp;A", "/neko/jinzo/hika-tenteki-qa/", "一人でする・針の向き・ふくらみ・入れすぎたとき"),
             ("猫の腎臓の検査値 早見表", "/neko/jinzo/kensachi/", "クレアチニン・BUN・SDMAの範囲とステージ。印刷できる記録表つき"),
             ("猫のインスリン注射の記録表", "/neko/tonyo/insulin-kirokuhyo/", "朝夕の時刻・単位・場所を1か月分"),
             ("猫の薬の飲ませ方と投薬チェック表", "/neko/kusuri/", "おやつで包む・直接飲ませる手順"),
             ("猫のてんかん 発作の記録表", "/neko/tenkan-kirokuhyo/", "続いた時間・様子と、連絡の目安。印刷できます"),
             ("猫の体型の早見表（BCS）", "/neko/bcs/", "肋骨・くびれ・お腹の線で9段階"),
             ("猫の飲水量の測り方と計算", "/neko/insuiryo/", "1日に飲んだ水を、体重1kgあたりで"),
             ("猫の年齢 人間換算", "/neko/nenrei/", "早見表と計算ツール。1歳で15歳、以降1年に4歳"),
             ("猫のカロリー計算", "/neko/calorie/", "体重から1日に必要なカロリーとフードの量"),
             ("猫の体重 平均と標準", "/neko/taiju/", "品種別・オスメス別と、子猫の週齢ごとの目安"),
             ("猫のおしっこの回数と記録表", "/neko/oshikko/", "1日何回？目安と、1か月分のトイレの記録表"),
             ("猫の体温の測り方と記録表", "/neko/taion/", "平熱の範囲・測り方・印刷できる記録表"),
             ("猫の心拍数カウンター", "/neko/shinpakusu/", "15秒タップして、1分あたりの回数を出します"),
             ("猫の腎臓病 ごはんの記録表", "/neko/jinzo/gohan-kirokuhyo/", "療法食への切り替えと、食べた割合の記録")],
    "inu": [("犬の呼吸数カウンター", "/inu/kokyusu/", "寝ているときの呼吸を30秒タップして数えます"),
            ("犬の呼吸数の記録表", "/inu/kokyusu/kirokuhyo/", "呼吸数を1か月分。印刷できます"),
            ("犬の皮下点滴の記録表", "/inu/jinzo/hika-tenteki-kirokuhyo/", "量と刺した場所を1か月分。印刷できます"),
            ("犬のインスリン注射の記録表", "/inu/tonyo/insulin-kirokuhyo/", "朝夕の時刻・単位・場所を1か月分"),
            ("犬の薬の飲ませ方と投薬チェック表", "/inu/kusuri/", "おやつで包む・直接飲ませる・液体の薬"),
            ("犬のてんかん 発作の記録表", "/inu/tenkan-kirokuhyo/", "続いた時間・様子と、救急の目安。印刷できます"),
            ("犬の体型の早見表（BCS）", "/inu/bcs/", "肋骨・くびれ・お腹の線で9段階"),
            ("犬の飲水量の測り方と計算", "/inu/insuiryo/", "1日に飲んだ水を、体重1kgあたりで"),
            ("犬の年齢 人間換算", "/inu/nenrei/", "小型犬・中型犬・大型犬の早見表と計算ツール"),
            ("犬のカロリー計算", "/inu/calorie/", "体重から1日に必要なカロリーとフードの量"),
            ("犬のおしっこの回数と記録表", "/inu/oshikko/", "間隔と量の目安と、1か月分の記録表"),
            ("犬の体温の測り方と記録表", "/inu/taion/", "平熱の範囲・測り方・印刷できる記録表"),
            ("犬の心拍数カウンター", "/inu/shinpakusu/", "15秒タップして、1分あたりの回数を出します"),
            ("犬の心臓病 咳の記録表", "/inu/shinzo/seki-kirokuhyo/", "咳の時間帯・きっかけを1か月分。印刷できます"),
            ("犬の腎臓病の食事と記録表", "/inu/jinzo/gohan-kirokuhyo/", "療法食・おやつ・食べてはいけないもの"),
            ("犬種別の成犬の体重", "/inu/taiju/", "20犬種の標準体重と、量り方")],
}


def related_html(path, related=None):
    seg = path.strip("/").split("/")[0]
    items = related or [x for x in RELATED.get(seg, []) if x[1] != path]
    if not items:
        return ""
    return ('\n<div class="noprint">\n' + sec("あわせて使える道具・読みもの") + "\n"
            + cards([(n, h, t, None) for n, h, t in items])
            + '\n<p class="updated">このページの更新日 <time datetime="%s">%s</time>　運営: <a href="/#about">おまもりカルテ</a></p>\n</div>'
            % (page_date(path), page_date(path).replace("-", "/")))


def write_page(path, title, desc, h1, tag, body, crumbs=None, color="brand", extra_ld=None, scripts="",
               hero=None, alternates=None, privacy=None, wrap=True, extra_css="", lang="ja", foot=None, nav=None, wide=False,
               article=False, related=None):
    """hero を渡さなければ下層ページの見出し帯を作る。wrap=True で本文を .page（読みやすい幅）に入れる。"""
    accent, dark, soft = COLORS[color]
    url = BASE + path
    body = photos.insert(path, body)
    lds = []
    if path == "/":
        lds.append(dict({"@context": "https://schema.org"}, **ORG))
        lds.append({"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE + "/", "inLanguage": "ja"})
    if crumbs:
        lds.append(crumbs_ld(crumbs))
    lds += (extra_ld or [])
    if article:
        # 読みもの・道具のページ: 目次、更新日、関連リンク、Article の構造化データ
        body = add_toc(body + related_html(path, related))
        lds.append({"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc, "inLanguage": "ja",
                    "mainEntityOfPage": url, "image": BASE + "/img/og.png", "datePublished": PUBLISHED.get(path, TODAY),
                    "dateModified": page_date(path), "author": ORG, "publisher": ORG})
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
    note_lastmod(path, page)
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
    for keys, ic in ((("kirokuhyo", "rinyushoku/check", "kensachi", "tenteki-qa", "hinmoku", "calendar", "hannou"), "sheet"), (("nenrei", "calorie", "insuiryo"), "calc"),
                     (("bcs", "taiju"), "scale"), (("kusuri",), "pill"), (("oshikko",), "drop"), (("taion",), "temp"), (("shinpakusu",), "heart"), (("tamago", "zenran"), "egg"), (("rinyushoku",), "bowl")):
        if any(k in href for k in keys):
            return '<svg viewBox="0 0 40 40" aria-hidden="true"><use href="#ic-%s"/></svg>' % ic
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
            ("猫の心臓病", "/neko/shinzo/", "症状・検査・ステージと、寝ているときの呼吸数", None),
            ("猫の呼吸数カウンター", "/neko/kokyusu/", "寝ているときの呼吸を、30秒タップして数えます", None),
        ]),
        group("inu", "犬", "心臓病・腎臓病・糖尿病", [
            ("犬の心臓病", "/inu/shinzo/", "寝ているときの呼吸数・お薬・咳。アプリ（わん心ノート）", None),
            ("犬の腎臓病", "/inu/jinzo/", "皮下点滴・ごはん・体重。印刷できる記録表", None),
            ("犬の糖尿病", "/inu/tonyo/", "インスリンと血糖値。印刷できる記録表", None),
            ("犬のてんかん", "/inu/tenkan/", "原因・検査・治療の流れ。印刷できる発作の記録表", None),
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
    ("猫の心臓病（肥大型心筋症）", "/neko/shinzo/", "症状・検査・ステージ・治療の流れと、寝ているときの呼吸数", "neko shinzo"),
    ("犬のてんかん", "/inu/tenkan/", "原因・発作の様子・検査・治療の流れと、記録のしかた", "inu"),
    ("猫の膀胱炎・尿路結石", "/neko/bokoen/", "症状・原因・治療の流れと、ストルバイトの療法食", "neko"),
    ("犬の膀胱炎・尿路結石", "/inu/bokoen/", "症状・結石の種類・治療の流れと、療法食", "inu"),
    ("犬のクッシング症候群", "/inu/cushing/", "症状・検査・治療の流れと、記録のしかた", "inu"),
    ("犬の膵炎", "/inu/suien/", "症状・検査・治療の流れと、低脂肪の食事", "inu"),
    ("犬の気管虚脱", "/inu/kikankyodatsu/", "咳の特徴・グレード・治療の流れと、記録のしかた", "inu"),
    ("犬の甲状腺機能低下症", "/inu/kojosen/", "症状・検査・治療の流れと、記録のしかた", "inu"),
    ("犬のアジソン病", "/inu/addison/", "症状・検査・治療の流れと、急に悪くなったとき", "inu"),
    ("猫が吐く", "/neko/haku/", "毛玉・黄色い液・毎日吐くとき。病院へ行く目安と記録表", "neko"),
    ("猫の下痢・血便", "/neko/geri/", "病院へ行く目安・原因と、印刷できる便の記録表", "neko"),
    ("猫の便秘", "/neko/benpi/", "何日で受診？原因・治療と、印刷できる便の記録表", "neko jinzo"),
    ("猫風邪・くしゃみ", "/neko/kaze/", "症状・治るまでの日数・うつり方・治療の流れ", "neko"),
    ("猫の口内炎・歯周病", "/neko/konaien/", "症状・原因・治療の流れと、抜歯のあと", "neko"),
    ("猫エイズ・猫白血病", "/neko/aids-hakketsubyo/", "2つの違い・検査・ほかの猫との暮らし方", "neko"),
    ("犬が吐く", "/inu/haku/", "黄色い液・白い泡・未消化。病院へ行く目安と記録表", "inu"),
    ("犬の下痢・血便", "/inu/geri/", "病院へ行く目安・食事と、印刷できる便の記録表", "inu"),
    ("犬の認知症", "/inu/ninchisho/", "症状・夜鳴きの原因・治療の流れと、おうちの工夫", "inu"),
    ("犬の腎臓病の食事と記録表", "/inu/jinzo/gohan-kirokuhyo/", "療法食・おやつ・食べてはいけないものと、1か月分の記録表", "inu jinzo"),
    ("子どもの食物アレルギーと、おうちの記録", "/kodomo/allergy/", "食べたもの・症状・負荷試験と自宅での摂取の経過", "kodomo allergy"),
    ("猫の薬の飲ませ方と、投薬チェック表", "/neko/kusuri/", "おやつで包む・直接飲ませる手順、飲ませたあとの水。印刷できるチェック表", "neko jinzo kojosen"),
    ("犬の薬の飲ませ方と、投薬チェック表", "/inu/kusuri/", "おやつで包む・直接飲ませる手順、液体の薬。印刷できるチェック表", "inu shinzo jinzo"),
    ("犬のてんかん 発作の記録表", "/inu/tenkan-kirokuhyo/", "発作が起きたらすること、救急の目安、印刷できる記録表", "inu"),
    ("猫のてんかん 発作の記録表", "/neko/tenkan-kirokuhyo/", "発作が起きたらすること、連絡の目安、印刷できる記録表", "neko"),
    ("猫の体型の早見表（BCS）", "/neko/bcs/", "肋骨・くびれ・お腹の線で、体型を9段階で見る", "neko"),
    ("犬の体型の早見表（BCS）", "/inu/bcs/", "肋骨・くびれ・お腹の線で、体型を9段階で見る", "inu"),
    ("猫の飲水量の測り方と計算", "/neko/insuiryo/", "1日に飲んだ水を測る方法と、体重1kgあたりの計算、資料の目安", "neko jinzo tonyo"),
    ("犬の飲水量の測り方と計算", "/inu/insuiryo/", "1日に飲んだ水を測る方法と、体重1kgあたりの計算、資料の目安", "inu jinzo tonyo"),
    ("猫の年齢 人間換算", "/neko/nenrei/", "環境省の目安をもとにした早見表と計算ツール。何歳からシニアかも", "neko"),
    ("犬の年齢 人間換算", "/inu/nenrei/", "小型犬・中型犬と大型犬に分けた早見表と計算ツール", "inu"),
    ("猫のカロリー計算", "/neko/calorie/", "体重から1日に必要なカロリーとフードのグラム数。AAHAの計算式", "neko"),
    ("犬のカロリー計算", "/inu/calorie/", "体重から1日に必要なカロリーとフードのグラム数。AAHAの計算式", "inu"),
    ("猫の体重 平均と標準", "/neko/taiju/", "品種別・オスメス別の平均と、子猫の週齢ごとの体重", "neko"),
    ("犬種別の成犬の体重", "/inu/taiju/", "登録の多い20犬種の標準体重（FCI・AKC）と量り方", "inu"),
    ("猫の腎臓の検査値 早見表", "/neko/jinzo/kensachi/", "クレアチニン・BUN・SDMAの範囲とステージ。印刷できる記録表つき", "neko jinzo"),
    ("猫の皮下点滴の困りごとQ&amp;A", "/neko/jinzo/hika-tenteki-qa/", "一人でする・針の向き・ふくらみ・入れすぎたとき", "neko jinzo"),
    ("猫の腎臓病 ごはんの記録表", "/neko/jinzo/gohan-kirokuhyo/", "療法食への切り替えの進め方と、食べた割合を残す1か月分の表", "neko jinzo"),
    ("猫のおしっこの回数と記録表", "/neko/oshikko/", "1日何回？資料にある目安と、1か月分のトイレの記録表", "neko jinzo tonyo"),
    ("犬のおしっこの回数と記録表", "/inu/oshikko/", "外へ出る間隔と量の目安、1か月分のおしっこの記録表", "inu jinzo tonyo"),
    ("猫の体温の測り方と記録表", "/neko/taion/", "平熱の範囲、おうちでの測り方、印刷できる記録表", "neko"),
    ("犬の体温の測り方と記録表", "/inu/taion/", "平熱の範囲、おうちでの測り方、印刷できる記録表", "inu"),
    ("猫の心拍数カウンター", "/neko/shinpakusu/", "15秒タップして数える。資料にある目安と触り方", "neko"),
    ("犬の心拍数カウンター", "/inu/shinpakusu/", "15秒タップして数える。資料にある目安と触り方", "inu shinzo"),
    ("犬の心臓病 咳の記録表", "/inu/shinzo/seki-kirokuhyo/", "咳の原因と、時間帯・きっかけを残す1か月分の表", "inu shinzo"),
    ("離乳食の進め方カレンダー", "/kodomo/rinyushoku/calendar/", "月齢別の早見表と、印刷できる1か月のカレンダー", "kodomo allergy"),
    ("離乳食のアレルギー反応と記録", "/kodomo/allergy/hannou/", "出るまでの時間・出る場所・救急の目安。印刷できる記録表つき", "kodomo allergy"),
    ("食物アレルギーの表示品目一覧", "/kodomo/allergy/hinmoku/", "28品目から29品目へ。義務9・推奨20とラベルの見かた", "kodomo allergy"),
    ("離乳食の食材チェック表", "/kodomo/rinyushoku/check/", "はじめて食べた日・量・様子。アレルギー表示29品目つき（印刷用）", "kodomo allergy"),
    ("離乳食の卵の進め方", "/kodomo/rinyushoku/tamago/", "卵黄から全卵へ。国のガイドの目安量と記録表", "kodomo allergy"),
    ("離乳食 はじめての食材一覧", "/kodomo/rinyushoku/", "35の食材ごとに、いつから・月齢別の量と固さ・アレルギー表示", "kodomo allergy"),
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
            ("猫の心臓病", "/neko/shinzo/", "肥大型心筋症の症状・検査・ステージと、呼吸数の記録", None),
            ("猫の膀胱炎・尿路結石", "/neko/bokoen/", "すぐ病院へ行くサイン・原因・療法食はいつまで", None),
            ("猫が吐く", "/neko/haku/", "毛玉・黄色い液・毎日吐くとき。病院へ行く目安と記録表", None),
            ("猫の下痢・血便", "/neko/geri/", "病院へ行く目安・原因と、印刷できる便の記録表", None),
            ("猫の便秘", "/neko/benpi/", "何日で受診？原因・治療と、印刷できる便の記録表", None),
            ("猫風邪・くしゃみ", "/neko/kaze/", "症状・治るまでの日数・うつり方・治療の流れ", None),
            ("猫の口内炎・歯周病", "/neko/konaien/", "症状・原因・治療の流れと、抜歯のあと", None),
            ("猫エイズ・猫白血病", "/neko/aids-hakketsubyo/", "2つの違い・検査・ほかの猫との暮らし方", None),
        ]),
        sec("ブラウザで使える道具"),
        cards([
            ("猫の呼吸数カウンター", "/neko/kokyusu/", "寝ているときの呼吸を30秒タップして数えます", None),
            ("皮下点滴の記録表", "/neko/jinzo/hika-tenteki-kirokuhyo/", "日付・量・刺した場所を1か月分。印刷できます", None),
            ("インスリン注射の記録表", "/neko/tonyo/insulin-kirokuhyo/", "朝夕の時刻・単位・場所・食べた量を1か月分。印刷できます", None),
            ("呼吸数の記録表", "/neko/kokyusu/kirokuhyo/", "寝ているときの呼吸数を1か月分。印刷できます", None),
            ("飲水量の測り方と計算", "/neko/insuiryo/", "1日に飲んだ水を測って、体重1kgあたりの量を出します", None),
            ("年齢の人間換算", "/neko/nenrei/", "早見表と計算ツール。何歳からシニアかも", None),
            ("カロリー計算", "/neko/calorie/", "体重から1日に必要なカロリーとフードの量", None),
            ("体重の平均と標準", "/neko/taiju/", "品種別・オスメス別と、子猫の週齢ごとの目安", None),
        ]),
        sec("おうちケアの読みもの"),
        cards([
            ("腎臓の検査値 早見表", "/neko/jinzo/kensachi/", "クレアチニン・BUN・SDMAの範囲とステージ。印刷できる記録表つき", None),
            ("皮下点滴の困りごとQ&amp;A", "/neko/jinzo/hika-tenteki-qa/", "一人でする・針の向き・ふくらみ・入れすぎたとき", None),
            ("腎臓病 ごはんの記録表", "/neko/jinzo/gohan-kirokuhyo/", "療法食への切り替えと、食べた割合の記録。印刷できます", None),
            ("おしっこの回数と記録表", "/neko/oshikko/", "1日何回？目安と、1か月分のトイレの記録表", None),
            ("体温の測り方と記録表", "/neko/taion/", "平熱の範囲・測り方・印刷できる記録表", None),
            ("心拍数カウンター", "/neko/shinpakusu/", "15秒タップして、1分あたりの回数を出します", None),
            ("薬の飲ませ方と投薬チェック表", "/neko/kusuri/", "おやつで包む・直接飲ませる手順。飲ませたあとの水", None),
            ("てんかん 発作の記録表", "/neko/tenkan-kirokuhyo/", "発作が起きたらすることと、連絡の目安。印刷できます", None),
            ("体型の早見表（BCS）", "/neko/bcs/", "肋骨・くびれ・お腹の線で、体型を9段階で見ます", None),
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
            ("犬のてんかん", "/inu/tenkan/", "原因・検査・治療の流れと、発作の記録", None),
            ("犬のクッシング症候群", "/inu/cushing/", "症状・検査・治療の流れと、薬が効きすぎたサイン", None),
            ("犬の膵炎", "/inu/suien/", "症状・検査・治療の流れと、低脂肪の食事", None),
            ("犬の気管虚脱", "/inu/kikankyodatsu/", "咳の特徴・グレード・治療の流れと、おうちの工夫", None),
            ("犬の膀胱炎・尿路結石", "/inu/bokoen/", "症状・結石の種類・療法食はいつまで", None),
            ("犬の甲状腺機能低下症", "/inu/kojosen/", "症状・検査の見方・治療の流れ", None),
            ("犬のアジソン病", "/inu/addison/", "症状・急に悪くなったとき・生涯の治療", None),
            ("犬が吐く", "/inu/haku/", "黄色い液・白い泡・未消化。病院へ行く目安と記録表", None),
            ("犬の下痢・血便", "/inu/geri/", "病院へ行く目安・食事と、印刷できる便の記録表", None),
            ("犬の認知症", "/inu/ninchisho/", "症状・夜鳴きの原因・治療の流れと、おうちの工夫", None),
        ]),
        sec("ブラウザで使える道具"),
        cards([
            ("犬の呼吸数カウンター", "/inu/kokyusu/", "寝ているときの呼吸を30秒タップして数えます", None),
            ("皮下点滴の記録表", "/inu/jinzo/hika-tenteki-kirokuhyo/", "日付・量・刺した場所を1か月分。印刷できます", None),
            ("インスリン注射の記録表", "/inu/tonyo/insulin-kirokuhyo/", "朝夕の時刻・単位・場所・食べた量を1か月分。印刷できます", None),
            ("呼吸数の記録表", "/inu/kokyusu/kirokuhyo/", "寝ているときの呼吸数を1か月分。印刷できます", None),
            ("飲水量の測り方と計算", "/inu/insuiryo/", "1日に飲んだ水を測って、体重1kgあたりの量を出します", None),
            ("年齢の人間換算", "/inu/nenrei/", "小型犬・中型犬・大型犬の早見表と計算ツール", None),
            ("カロリー計算", "/inu/calorie/", "体重から1日に必要なカロリーとフードの量", None),
            ("犬種別の成犬の体重", "/inu/taiju/", "20犬種の標準体重と、量り方", None),
        ]),
        sec("おうちケアの読みもの"),
        cards([
            ("腎臓病の食事と記録表", "/inu/jinzo/gohan-kirokuhyo/", "療法食・おやつ・食べてはいけないもの。印刷できる記録表つき", None),
            ("心臓病 咳の記録表", "/inu/shinzo/seki-kirokuhyo/", "咳の原因と、時間帯・きっかけを1か月分。印刷できます", None),
            ("おしっこの回数と記録表", "/inu/oshikko/", "間隔と量の目安と、1か月分の記録表", None),
            ("体温の測り方と記録表", "/inu/taion/", "平熱の範囲・測り方・印刷できる記録表", None),
            ("心拍数カウンター", "/inu/shinpakusu/", "15秒タップして、1分あたりの回数を出します", None),
            ("薬の飲ませ方と投薬チェック表", "/inu/kusuri/", "おやつで包む・直接飲ませる手順。液体の薬", None),
            ("てんかん 発作の記録表", "/inu/tenkan-kirokuhyo/", "発作が起きたらすることと、救急の目安。印刷できます", None),
            ("体型の早見表（BCS）", "/inu/bcs/", "肋骨・くびれ・お腹の線で、体型を9段階で見ます", None),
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
            ("離乳食のアレルギー反応と記録", "/kodomo/allergy/hannou/", "出るまでの時間・出る場所・救急の目安。印刷できる記録表つき", None),
            ("食物アレルギーの表示品目一覧", "/kodomo/allergy/hinmoku/", "28品目から29品目へ。義務9・推奨20とラベルの見かた", None),
        ]),
        sec("離乳食の記録"),
        cards([
            ("離乳食の進め方カレンダー", "/kodomo/rinyushoku/calendar/", "月齢別の早見表と、印刷できる1か月のカレンダー", None),
            ("離乳食の食材チェック表", "/kodomo/rinyushoku/check/", "はじめて食べた日・量・様子。アレルギー表示29品目つき。印刷できます", None),
            ("離乳食の卵の進め方", "/kodomo/rinyushoku/tamago/", "卵黄から全卵へ。国のガイドの目安量と記録表", None),
            ("離乳食 はじめての食材一覧", "/kodomo/rinyushoku/", "トマト・豆腐・ヨーグルト・しらすなど35食材の、いつから・量・表示", None),
        ]),
    ])
    write_page("/kodomo/", "子どもの持病とおうちの記録｜食物アレルギー",
               "食物アレルギーのお子さんと暮らす保護者の方へ。食べたもの・症状・負荷試験の経過を記録して、受診で見せやすくするアプリをまとめています。記録は無料・広告なし。",
               "子どもの持病と、おうちの記録", "食物アレルギー", body, crumbs=[("子ども", "/kodomo/")])


# ---------- 病気ごとの入口 ----------
def disease_hub(path, crumbs, color, title, desc, h1, tag, who, items, tools, app, qas, about=None, sources=None, sheet=None):
    """items: (見出し, 説明)。tools: cards() の形。app: HTMLの文 または None。
    about: 病気そのものの説明（HTMLの部品のリスト）。渡すと記事ページとして出す。sources: 出典。
    sheet: (見出し, 印刷ボタンの文字, 表のHTML)。渡すと、印刷したときは表だけが出る。"""
    doctor = DOCTOR[path.split("/")[1]]
    feats = '<ul class="karte">\n' + "\n".join("  <li><div><b>%s</b><p>%s</p></div></li>" % (a, b) for a, b in items) + "\n</ul>"
    faq_html, faq_ld = faq(qas)
    parts = ['<p class="intro">%s</p>' % who] + list(about or []) + [
             sec("おうちでつけておくと、診察で伝えやすいこと"), feats,
             '<p class="aside">全部をつける必要はありません。どれを優先するかは、%sに聞いてみてください。</p>' % doctor]
    if sheet:
        parts = ['<div class="noprint">'] + parts + ["</div>", sec(sheet[0]), print_btn(sheet[1]), sheet[2], '<div class="noprint">']
    if tools:
        parts += [sec("使える道具"), cards(tools)]
    if app:
        parts += [sec("アプリ"), appcard(app)]
    parts += [sec("よくある質問"), faq_html]
    if sources:
        parts.append(sources_html(sources))
    if about:
        parts.append('<p class="disclaimer">このページは、公開されている資料の紹介と、記録のしかたの案内です。診断・治療・お薬や点滴の量の判断はしません。症状だけで病気かどうかは分かりません。気になることは、%sにご相談ください。</p>' % (doctor if doctor.startswith('主治医') else 'かかりつけの' + doctor))
    else:
        parts.append('<p class="disclaimer">このページは記録のしかたの紹介です。診断・治療・お薬や点滴の量の判断はしません。体調やお薬のことは、%sにご相談ください。</p>' % (doctor if doctor.startswith('主治医') else 'かかりつけの' + doctor))
    if sheet:
        parts.append("</div>")
    write_page(path, title, desc, h1, tag, "\n".join(parts), crumbs=crumbs, color=color, extra_ld=[faq_ld], article=bool(about))


SRC_CORNELL_CKD2 = ("Cornell Feline Health Center「Chronic Kidney Disease」（2025年1月更新）", "https://www.vet.cornell.edu/node/4058",
                    "腎臓の働き、かかる割合、症状、検査の種類、治療の種類")
SRC_IRIS_STAGE26 = ("IRIS「IRIS Staging of CKD」（2026年改訂）", "https://www.iris-kidney.com/s/IRIS_staging_guidelines-2026.pdf",
                    "猫のステージ1〜4のクレアチニン・SDMA、尿たんぱくと血圧の区分")
SRC_IRIS_CAT_TX = ("IRIS「Treatment Recommendations for CKD in Cats」（2026年）", "https://www.iris-kidney.com/s/IRIS_CAT_Treatment_Recommendations_-2026.pdf",
                   "ステージごとの治療の内容、療法食を始める段階、血圧の確認の間隔")
SRC_ACVIM_MMVD = ("ACVIM consensus guidelines for the diagnosis and treatment of myxomatous mitral valve disease in dogs（J Vet Intern Med 2019）",
                  "https://pmc.ncbi.nlm.nih.gov/articles/PMC6524084/",
                  "かかりやすい犬、ステージA〜Dの定義、B2の基準、A・B1で薬をすすめないこと、再検査の間隔")
SRC_TUFTS_DOG = ("Tufts University Cummings School「Heart Disease - Dogs」",
                 "https://vet.tufts.edu/foster-hospital-small-animals/specialty-services/cardiology/heartsmart/heart-disease-dogs",
                 "病気のしくみ、心不全の症状、検査の種類、治療の種類、定期的な血液検査")


SRC_CORNELL_DM2 = ("Cornell Feline Health Center「Feline Diabetes」",
                   "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/feline-diabetes",
                   "かかる割合と危険因子、症状、検査、治療の種類、寛解、低血糖とケトアシドーシス、おうちで見ること")
SRC_ICC_DM2 = ("International Cat Care「Diabetes mellitus in cats」", "https://icatcare.org/articles/diabetes-mellitus-in-cats",
               "症状、治療の選択肢、毎日の記録の項目、低血糖のサイン")
SRC_AAHA_CAT26 = ("AAHA「2026 AAHA Diabetes Management Guidelines for Cats」（J Am Anim Hosp Assoc 2026）", "https://www.aaha.org/resources/2026-aaha-diabetes-management-guidelines-for-cats/",
                  "診断の考え方、飲み薬（SGLT2阻害薬）の位置づけ、寛解の定義と割合、検査の間隔")
SRC_ISFM_DM = ("ISFM Consensus Guidelines on the Practical Management of Diabetes Mellitus in Cats（J Feline Med Surg 2015）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11148891/",
               "飼い主がつける日誌の項目、ストレスによる高血糖")
SRC_MERCK_DM = ("Merck Veterinary Manual（飼い主向け）「Disorders of the Pancreas in Cats」", "https://www.merckvetmanual.com/cat-owners/hormonal-disorders-of-cats/disorders-of-the-pancreas-in-cats",
                "病気の説明、ゆっくり進むこと、低血糖・ケトアシドーシスは緊急")
SRC_CORNELL_HT = ("Cornell Feline Health Center「Hyperthyroidism in Cats」（2026年4月更新）",
                  "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/hyperthyroidism-cats",
                  "病気のしくみ、症状、検査、4つの治療とその特徴、心臓と血圧")
SRC_ICC_HT = ("International Cat Care「Hyperthyroidism in cats」（2025年9月更新）", "https://icatcare.org/articles/hyperthyroidism-in-cats",
              "かかる年齢、がんの割合、症状、追加の検査、療法食の与え方、腎臓病との関係")
SRC_AAFP_HT = ("2016 AAFP Guidelines for the Management of Feline Hyperthyroidism（J Feline Med Surg 2016）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11132203/",
               "かかる割合、薬の副作用、治療後の腎臓の数値、検査の間隔、血圧")
SRC_MERCK_HT = ("Merck Veterinary Manual（飼い主向け）「Disorders of the Thyroid Gland in Cats」", "https://www.merckvetmanual.com/cat-owners/hormonal-disorders-of-cats/disorders-of-the-thyroid-gland-in-cats",
                "症状、療法食はそれだけを食べる、薬を始めたあとの検査の間隔")


def neko_tonyo_about():
    return [
        sec("どんな病気か"),
        '<p class="intro"><b>糖尿病</b>は、インスリンが足りない、または効きにくいために、血液の中の糖が高い状態が続く病気です（Merck Veterinary Manual）。猫の糖尿病の多くは、人の2型糖尿病に似たタイプとされています（Cornell大学）。</p>',
        karte([("かかる割合", "Cornell大学は、一生のうちに糖尿病と診断される猫を100〜500頭に1頭と見積もっています。"),
               ("なりやすい条件", "肥満、年齢が高いこと、運動不足、オス、ステロイド薬の使用が挙げられています。太っている猫は、適正体重の猫の最大4倍なりやすいとされています（Cornell大学）。")]),
        sec("よくある症状"),
        karte([("食欲はあるのに、体重が減る", "Cornell大学は、これと「水とおしっこが増える」の2つを、いちばん多いサインとしています。"),
               ("水をたくさん飲む・おしっこが増える", "トイレの固まりが大きくなる、数が増える、といった変化で気づくことがあります。"),
               ("よく食べる・毛並みが悪くなる", "International Cat Careが挙げています。"),
               ("後ろ足のかかとを地面につけて歩く", "後ろ足に力が入りにくくなり、かかとを下げて歩くことがあります（International Cat Care、Cornell大学）。")]),
        '<p class="aside"><b>これらは、ほかの病気でも起こります。</b>ゆっくり進むので、はじめは気づきにくいとされています（Merck Veterinary Manual）。症状だけでは糖尿病かどうか分かりません。</p>',
        sec("病院で受ける検査"),
        karte([("血液と尿の検査", "血液と尿の両方で、糖が高い状態が続いていることを確かめて診断します（Cornell大学）。"),
               ("1回の数値では決まりません", "猫は、採血などのストレスで血糖値が一時的に上がります。そのため、何回か調べることがあります（Cornell大学、Merck Veterinary Manual）。"),
               ("フルクトサミン", "過去1〜2週間ほどの血糖の平均を見る血液検査です。ストレスの影響を受けにくいので、見分ける助けになります（Cornell大学、AAHA）。")]),
        sec("治療の流れ", "何を組み合わせるかは、その子の状態で獣医さんが決めます。"),
        table(["治療", "資料にある内容"],
              [("インスリンの注射", "治療の柱です。皮下に、およそ12時間ごとに打ちます（Cornell大学）"),
               ("食事", "炭水化物を抑えた食事が、血糖の調整をよくすることが示されています。ウェットフードだけにするのがよい子も多いとされています（Cornell大学）"),
               ("体重の管理", "太っている子は、獣医さんの管理のもとで、ゆっくり体重を減らします（Cornell大学）"),
               ("飲み薬<br><small>SGLT2阻害薬</small>", "1日1回の飲み薬です。新しく診断され、ほかは健康で、インスリンを使ったことのない猫が対象とされています。すべての猫に合うわけではなく、慎重に選ぶ必要があります（Cornell大学、AAHA）")], " stg"),
        '<p class="aside">インスリンの量や打つ回数は、このページには載せていません。<b>自己判断で量や回数を変えない</b>よう、どの資料にも書かれています。飲み薬が使えるかどうかは、かかりつけの獣医さんに確認してください。</p>',
        sec("寛解（かんかい）について"),
        '<p class="intro">治療を続けるうちに、インスリンや薬なしで血糖が保てるようになる猫がいます。これを<b>寛解</b>といいます。AAHAの2026年の指針は、インスリンや飲み薬なしで正常な血糖が4週間を超えて続く状態、と定義しています。</p>',
        karte([("どのくらいの猫が", "報告によって幅があります。AAHAの2026年の指針は、米国での平均としておよそ30％という数字を使うとしています。"),
               ("いつごろ", "寛解する猫の多くは、6か月以内とされています（AAHA）。Cornell大学は、診断から6か月以内に寛解しなければ、ほぼ生涯インスリンが必要になるとしています。"),
               ("治ったわけではありません", "AAHAは、寛解した猫は治ったのではなく、再発はよくあるとしています。寛解のあとも、定期的な検査が続きます。")]),
        '<h2 class="h2s">すぐ病院へ連絡するとき</h2>',
        karte([("低血糖のサイン", "力が入らない、ぐったりする、ふらつく、吐く、けいれん、意識がない（Cornell大学）。International Cat Careは、命に関わるので、こうした様子があればすぐ動物病院に連絡するよう書いています。"),
               ("けいれんしている・意識がないとき", "口に指や食べ物、飲み物を入れないよう書かれています（Cornell大学）。"),
               ("ケトアシドーシスのサイン", "吐く、下痢、食べない、ぐったりして倒れる（International Cat Care）。緊急の状態で、入院が必要とされています（Cornell大学）。")]),
        '<p class="aside">低血糖のときに家で何をするかは、<b>あらかじめ、かかりつけの獣医さんと決めておいてください。</b>注射の記録表のページにも、サインをまとめています: <a href="/neko/tonyo/insulin-kirokuhyo/">インスリン注射の記録表</a></p>',
    ]


def neko_kojosen_about():
    return [
        sec("どんな病気か"),
        '<p class="intro">首にある<b>甲状腺</b>が大きくなり、甲状腺ホルモン（T3・T4）が出すぎる病気です（Cornell大学）。体の代謝が上がりすぎて、やせる・落ち着かないなどの変化が出ます。</p>',
        karte([("中年以降の猫に多い病気です", "7歳未満ではまれとされています（International Cat Care）。AAFP（全米猫獣医師協会）の指針は、米国では10歳を超える猫の約10％に見られるとしています。"),
               ("原因のほとんどは、良性の変化です", "多くは腺腫という良性の腫瘍によります（Cornell大学）。悪性の腫瘍が原因のものは1〜2％未満とされています（International Cat Care）。")]),
        sec("よくある症状"),
        karte([("体重が減る・食欲が増える", "Cornell大学は、これと「水とおしっこが増える」を、いちばん多いサインとしています。"),
               ("水をたくさん飲む・おしっこが増える", "トイレの掃除の回数が増えた、という気づき方もあります（AAFP）。"),
               ("吐く・下痢・落ち着きがない", "活発になる、いらいらする、という変化として出ることもあります（Cornell大学、International Cat Care）。"),
               ("毛並みがぼさぼさになる", "毛がもつれる、脂っぽくなる（Cornell大学）。"),
               ("暑がる", "涼しい場所を探して座るようになる（International Cat Care）。"),
               ("元気や食欲が落ちる子も", "一部の猫では、逆に、ぐったりして食欲が落ちることがあります（International Cat Care）。")]),
        '<p class="aside"><b>これらは、ほかの病気でも起こります。</b>はじめは目立たず、少しずつ強くなるとされています（International Cat Care）。「年のわりに元気でよく食べる」と見えることもあります。</p>',
        sec("病院で受ける検査"),
        karte([("首を触る", "大きくなった甲状腺を、獣医さんが触って確かめます。"),
               ("血液のT4", "多くの猫は、甲状腺ホルモンのT4が高くなっています。T4が範囲の中に入る猫も少数いて、その場合は追加の検査（フリーT4など）をすることがあります（Cornell大学、International Cat Care）。"),
               ("全身の検査", "血球の数、血液の生化学、尿の検査をあわせて行います（AAFP）。心臓と腎臓の状態を見ることが大切とされています（Cornell大学）。"),
               ("血圧", "AAFPは、受診のたびに血圧を測るのが望ましいとしています。")]),
        sec("4つの治療"),
        '<p class="intro">治療には4つの方法があり、それぞれに良い点と気をつける点があります（Cornell大学、International Cat Care）。</p>',
        table(["治療", "資料にある特徴"],
              [("薬<br><small>抗甲状腺薬</small>", "ホルモンが作られるのを抑えます。病気を治すのではなく、抑える治療で、生涯続けます。飲み薬のほか、皮膚に塗るジェルもあります。手に入りやすく、費用は比較的かかりません。吐く・食欲が落ちる・元気がない・顔のかゆみなどの副作用が出ることがあります（Cornell大学、AAFP）"),
               ("放射性ヨウ素", "1回の注射で、およそ95％の猫が治るとされています。麻酔は要りません。治療のあと、決められた期間の入院が必要で、受けられる施設は限られます（Cornell大学、International Cat Care）"),
               ("手術", "甲状腺を取りのぞきます。多くは長く治った状態になりますが、全身麻酔が必要で、そばにある副甲状腺を傷つけるおそれがあります。選ばれることは少ないとされています（Cornell大学）"),
               ("食事<br><small>ヨウ素を抑えた療法食</small>", "その療法食だけを、ずっと食べ続ける必要があります。ほかのフードやおやつを食べると効かなくなります（Merck Veterinary Manual）。多頭飼いや外に出る猫では続けにくく、長く続けたときの影響は分かっていません（AAFP）")], " stg"),
        '<p class="aside">どの方法が合うかは、年齢・腎臓や心臓の状態・通える病院などで変わります。<b>日本で受けられる治療については、かかりつけの獣医さんに聞いてください。</b>お薬の量は、このページには載せていません。</p>',
        sec("腎臓・血圧・心臓との関係"),
        karte([("腎臓", "腎臓病と甲状腺の病気は、一緒に起こることが多いとされています（International Cat Care）。甲状腺の治療をすると、それまで見えていなかった腎臓の数値の上昇が分かることがあります。筋肉が減ってクレアチニンが低めに出ていたため、と説明されています（AAFP）。"),
               ("血圧と心臓", "高血圧や心臓の変化が起こることがありますが、甲状腺が落ち着くと、よくなることが多いとされています（Cornell大学）。")]),
        '<p class="aside">AAFPは、腎臓病がある猫でも甲状腺の治療をすすめています。甲状腺と腎臓の数値を<b>並べて残す</b>と、治療の前後の変化が見やすくなります。</p>',
        sec("薬を始めたあとの検査"),
        '<p class="intro">AAFPの指針では、薬を始めて2〜4週間後に最初の検査、量を変えたらその2〜4週間後にもう一度、落ち着いたら4〜6か月ごとに、T4・血球・生化学・尿を調べるとされています。副作用の多くは、始めて4〜6週間のうちに出るとされています。</p>',
    ]


SRC_FA_TEBIKI = ("厚生労働科学研究班「食物アレルギーの診療の手引き2023」（2026年4月10日版）", "https://www.foodallergy.jp/wp-content/uploads/2026/04/FAmanual2023_260410.pdf",
                 "症状の種類、タイプ、検査の考え方、必要最小限の除去、見直しの間隔、経過、経口免疫療法の位置づけ、発症予防")
SRC_FA_PORTAL = ("アレルギーポータル（日本アレルギー学会）「食物アレルギー」", "https://allergyportal.jp/knowledge/food/",
                 "子どもの割合、2時間以内、症状の割合、検査が陽性でも診断にならない、自宅で試さない、緊急時、6歳までの経過")
SRC_FA_CAA_SURVEY = ("消費者庁「令和6年度 食物アレルギーに関連する食品表示に関する調査研究事業 報告書」（令和6年9月）",
                     "https://www.caa.go.jp/policies/policy/food_labeling/food_sanitation/allergy/assets/food_labeling_cms204_241031_1.pdf",
                     "原因食物の割合（鶏卵・クルミ・牛乳）、クルミの増加、年齢別のはじめての発症")
SRC_FA_GL2021 = ("日本小児アレルギー学会「食物アレルギー診療ガイドライン2021」ダイジェスト版", "https://www.jspaci.jp/guide2021/",
                 "6歳で食べられるようになる割合（鶏卵・牛乳・小麦）、管理の原則")
SRC_FA_ERCA = ("環境再生保全機構「よくわかる食物アレルギー対応ガイドブック2021改訂版」", "https://www.erca.go.jp/yobou/pamphlet/form/00/archives_31321.html",
               "問診で聞かれること、食物日誌、エピペンを使ったあとも救急車を、成長曲線")
SRC_FA_HOIKU = ("厚生労働省「保育所におけるアレルギー対応ガイドライン（2019年改訂版）」（こども家庭庁サイト掲載）",
                "https://www.cfa.go.jp/assets/contents/node/basic_page/field_ref_resources/e4b817c9-5282-4ccc-b0d5-ce15d7b5018c/cc94d067/20240205_policies_hoiku_86.pdf",
                "検査だけでは診断できないこと、除去の定期的な見直し、はじめての食品は家庭で確かめてから")
SRC_FA_EPIPEN = ("日本小児アレルギー学会「一般向けエピペン®の適応」（2013年）", "https://www.jspaci.jp/gcontents/epipen/",
                 "エピペンを使うべき症状の一覧（消化器・呼吸器・全身の13の症状）")


def kodomo_allergy_about():
    return [
        sec("どんな病気か"),
        '<p class="intro"><b>食物アレルギー</b>は、特定の食べ物を食べたあとに、アレルギーの反応で皮膚・呼吸器・消化器、あるいは全身に症状が出ることをいいます（保育所におけるアレルギー対応ガイドライン）。</p>',
        karte([("子どもの割合", "アレルギーポータル（日本アレルギー学会）は、乳幼児では5〜10％、学童期以降は1〜3％と、年齢とともに減っていくとしています。"),
               ("成長とともに食べられるようになることが多い", "鶏卵・牛乳・小麦のアレルギーの多くは、6歳までに食べられるようになるとされています（アレルギーポータル）。")]),
        sec("原因になりやすい食べ物", "消費者庁の全国調査（令和5年・医療機関を受診した6,033例）の結果です。"),
        karte([("全体で多いもの", "鶏卵がいちばん多く26.7％、次いでクルミ15.2％、牛乳13.4％でした。クルミは前回の調査の7.6％から、約2倍に増えています。"),
               ("0歳ではじめて出るとき", "鶏卵・牛乳・小麦が中心で、鶏卵が6割を超えています。"),
               ("1〜2歳ではじめて出るとき", "鶏卵、クルミ、イクラの順でした。"),
               ("3〜6歳ではじめて出るとき", "クルミがいちばん多く、イクラ、落花生が続きます。クルミとカシューナッツで半数近くを占めました。")]),
        '<p class="aside">表示が義務・推奨になっている品目は <a href="/kodomo/allergy/hinmoku/">食物アレルギーの表示品目一覧</a> にまとめています。</p>',
        sec("症状"),
        '<p class="intro">ほとんどは<b>即時型</b>というタイプで、原因の食べ物を食べてから<b>2時間以内</b>に症状が出ます。およそ90％に皮膚の症状、およそ30％に呼吸器や粘膜の症状が見られます（アレルギーポータル）。</p>',
        karte([("皮膚", "赤くなる、じんましん、かゆみ、腫れ。"),
               ("口・のど・目・鼻", "口の中やのどの違和感、くちびるや舌の腫れ。"),
               ("呼吸器", "咳、ゼーゼーする、息が苦しい。"),
               ("消化器", "吐き気、吐く、おなかが痛い、下痢。"),
               ("全身", "元気がなくなる、ぐったりする、顔色が悪い、手足が冷たい、意識がもうろうとする。")]),
        '<p class="aside">いくつもの臓器に重い症状が急に出て、命に関わるおそれのある状態を<b>アナフィラキシー</b>といいます（アレルギーポータル）。出るまでの時間や出る場所のくわしい説明は <a href="/kodomo/allergy/hannou/">アレルギー反応と記録</a> のページにあります。</p>',
        sec("すぐ救急車を呼ぶとき"),
        '<p class="intro">アレルギーポータルは、緊急性の高い症状があらわれたら、すぐに救急車を呼び、処方されている場合はただちにアドレナリン自己注射薬（エピペン®）などを使うよう書いています。</p>',
        karte([("どの症状が当てはまるか", "日本小児アレルギー学会が、消化器・呼吸器・全身の13の症状を「一般向けエピペン®の適応」として示しています。くり返し吐き続ける、のどや胸が締め付けられる、ゼーゼーする呼吸、ぐったりしている、などです。一覧は学会のページで確認できます。"),
               ("エピペンを使ったあとも", "症状がよくなっても、かならず救急車を呼ぶよう書かれています（環境再生保全機構）。"),
               ("対応は、あらかじめ決めておく", "症状が出たときにどうするかは、主治医の先生から事前に指示を受けておいてください。")]),
        sec("病院での検査と診断"),
        karte([("問診", "診断にいちばん役立つ情報とされています。何を・どれだけ食べたか、食べてから何分後に、どんな症状が出て、どのくらい続いたか、同じことがくり返し起きたか、を聞かれます（環境再生保全機構）。"),
               ("血液検査・皮膚の検査", "特異的IgE抗体の血液検査や、皮膚プリックテストがあります。<b>陽性だからといって、食物アレルギーの診断にはなりません</b>（アレルギーポータル）。陽性でも、実際にはその食品を食べられる子どもが多いとされています（保育所におけるアレルギー対応ガイドライン）。"),
               ("食物経口負荷試験", "疑われる食品を、病院で実際に食べて、症状が出るかを確かめる検査です。すべての診療所や病院でできるわけではありません（アレルギーポータル）。")]),
        '<p class="aside"><b>原因かもしれない食べ物を、自宅で試すのは非常に危険です。</b>アレルギーポータルは「絶対にやめましょう」と書いています。IgG抗体の検査は、診断に使うことが推奨されていません（食物アレルギーの診療の手引き2023）。</p>',
        sec("治療と管理の考え方"),
        '<p class="intro">管理の原則は、<b>「正しい診断に基づいた、必要最小限の原因食物の除去」</b>です（食物アレルギーの診療の手引き2023、診療ガイドライン2021）。</p>',
        karte([("症状が出る食べ物だけを除く", "「念のため」「心配だから」と、必要以上に除く食べ物を増やさない、とされています（診療の手引き2023）。"),
               ("食べられる範囲までは食べる", "原因の食べ物でも、症状が出ない範囲までは食べることができます。その範囲は、食物経口負荷試験などで医師が確かめます。"),
               ("栄養の相談", "除去で栄養がかたよらないよう、医師や管理栄養士の指導を受けます。母子手帳の成長曲線で、身長と体重の経過を見ていくことも大切とされています。"),
               ("定期的に見直す", "除去を続ける場合は、1年後を目安にもう一度負荷試験を検討する、血液検査は乳幼児では6〜12か月ごとを目安にする、とされています（診療の手引き2023）。")]),
        '<p class="aside">少しずつ食べて慣らしていく<b>経口免疫療法</b>は、専門の医師が一定の条件のもとで行うもので、一般の診療としては推奨されていません。自己判断で行うのはたいへん危険とされています（診療の手引き2023、環境再生保全機構）。<b>食べる量や進め方は、かならず主治医の先生の指示に従ってください。</b></p>',
        sec("成長とともに、どう変わるか"),
        karte([("食べられるようになりやすいもの", "診療ガイドライン2021は、国内の報告として、6歳までに食べられるようになる割合を、鶏卵66％、牛乳84.8％、小麦66.3％としています。"),
               ("続きやすいもの", "甲殻類・そば・ピーナッツ・木の実類が原因の場合は、食べられるようになりにくいとされています（診療の手引き2023）。")]),
        '<p class="aside">いつ食べられるようになるかは、その子によって違います。このサイトとアプリは、見通しの判断をしません。</p>',
        sec("離乳食と予防"),
        karte([("離乳食の開始を遅らせない", "食物アレルギーが心配だからといって、離乳食の開始を遅らせることは推奨されていません。生後5〜6か月ごろが適当とされています（診療の手引き2023）。"),
               ("湿疹があるときは、まず受診", "湿疹は早めに治療して、よい状態にしておくことがすすめられています。離乳食の始め方も、そのときに相談します（アレルギーポータル）。"),
               ("お母さんの食事制限", "予防のために、妊娠中・授乳中の母親が食事を制限することは推奨されていません（診療の手引き2023）。")]),
        '<p class="aside">食材ごとの始め方は <a href="/kodomo/rinyushoku/">離乳食 はじめての食材一覧</a> にまとめています。</p>',
        sec("記録が役に立つ理由"),
        '<p class="intro">環境再生保全機構のガイドブックは、<b>食物日誌</b>をつけると食べたものと症状の関係がはっきりし、疑わしい食べ物が見つかることがある、としています。「食物日誌は宝の山です。悩んでいないで医師にみせてください」とも書かれています。安全に食べられた食品も、記録しておくようすすめています。</p>',
    ]


SRC_CORNELL_HCM = ("Cornell Feline Health Center「Hypertrophic Cardiomyopathy」（2025年5月更新）",
                   "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/hypertrophic-cardiomyopathy",
                   "病気のしくみ、見た目に分からない猫が多いこと、症状、高血圧・甲状腺の病気との見分け")
SRC_CORNELL_CM = ("Cornell Feline Health Center「Cardiomyopathy」（2024年3月更新）",
                  "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/cardiomyopathy",
                  "呼吸の異常と急な麻痺は緊急、早い段階では治療が要らない猫も多いこと、安静時の呼吸数")
SRC_TUFTS_CAT = ("Tufts University Cummings School「Heart Disease - Cats」",
                 "https://vet.tufts.edu/foster-hospital-small-animals/specialty-services/cardiology/heartsmart/heart-disease-cats",
                 "かかる年齢、心雑音がない猫も多いこと、気づきにくい変化、血栓のサイン")
SRC_TUFTS_DYSP = ("Tufts University Cummings School「Difficulty Breathing (Dyspnea)」",
                  "https://vet.tufts.edu/foster-hospital-small-animals/specialty-services/cardiology/heartsmart/heart-disease-symptoms/difficulty-breathing-dyspnea",
                  "口を開けた呼吸は緊急のことがある、呼吸数の数え方")
SRC_ICC_HEART = ("International Cat Care「Cardiomyopathy (heart disease) in cats」（2025年9月更新）", "https://icatcare.org/articles/cardiomyopathy-heart-disease-in-cats",
                 "病気のしくみ、心エコーは多くの猫で鎮静なしにできること、血栓のサイン")


def neko_shinzo_about():
    return [
        '<h2 class="h2s first">すぐ病院へ行くとき</h2>',
        karte([("呼吸が速い・苦しそう・口を開けて息をしている", "Tufts大学は、猫は犬のようにハアハアと息をしないのがふつうで、口を開けた呼吸は緊急のことがあるとしています。"),
               ("急に後ろ足が立たなくなった", "心臓でできた血のかたまりが、足の血管に詰まったおそれがあります。強く痛がって鳴く、足が冷たい、肉球や爪のつけ根が青や紫に見える、といった様子が挙げられ、すぐに診察を、とされています（Tufts大学）。"),
               ("失神した", "すぐに獣医師に連絡するよう書かれています（Tufts大学）。")]),
        sec("どんな病気か"),
        '<p class="intro">猫の心臓病でいちばん多いのは<b>肥大型心筋症（HCM）</b>です。心臓の筋肉の壁が厚くなり、心臓の働きが落ちていきます（Cornell大学）。壁が厚く硬くなると、中に入る血液が減り、心臓がうまくゆるめなくなります（International Cat Care）。</p>',
        karte([("かかる割合", "ACVIM（米国獣医内科学会）の指針は、猫全体のおよそ15％と見積もっています。"),
               ("多い年齢", "Tufts大学は、若い猫から中年（6〜12歳ごろ）に多いものの、どの年齢でも起こるとしています。"),
               ("かかりやすい品種", "メインクーン、ラグドール、ブリティッシュショートヘア、ペルシャ、ベンガル、スフィンクス、ノルウェージャンフォレストキャットなど。ただし、かかっている猫の多くは雑種です（ACVIM）。")]),
        sec("よくある症状"),
        karte([("見た目には分からない猫が多い", "Cornell大学は、この病気の猫の多くは具合が悪そうに見えないとしています。"),
               ("呼吸が速い・苦しそう", "いちばん多いサインとされています（ACVIM）。"),
               ("隠れる・食欲が落ちる", "ベッドの下やクローゼットなど、静かな場所に隠れることがあります（Tufts大学）。"),
               ("なんとなく元気がない", "遊ばなくなる、人のそばに来なくなる、疲れやすい、といった小さな変化も挙げられています（Tufts大学）。"),
               ("咳は少ない", "犬と違い、猫では心臓病で咳が出ることは少ないとされています（Tufts大学、Merck Veterinary Manual）。")]),
        '<p class="aside"><b>心雑音だけでは分かりません。</b>心雑音がないのに病気の猫も多く（Tufts大学）、健康な猫の30〜45％にも心雑音があるとされています（ACVIM）。心雑音を指摘されたら、くわしい検査について獣医さんに相談してください。</p>',
        sec("病院で受ける検査"),
        karte([("心エコー（超音波）", "診断の決め手になる検査です（ACVIM）。多くの猫では、鎮静や麻酔なしで受けられます（International Cat Care）。"),
               ("胸のX線", "心不全で肺や胸に水がたまっていないかを見ます（Cornell大学）。"),
               ("NT-proBNP（血液検査）", "くわしい検査が必要な猫を見つける助けになります。これだけで診断はできません（Cornell大学）。"),
               ("血圧と甲状腺の検査", "高血圧や甲状腺機能亢進症でも、心臓の壁が厚くなります。診断の前に、この2つではないことを確かめます（Cornell大学）。")]),
        sec("ステージ（ACVIMの区分）"),
        table(["ステージ", "どんな状態か"],
              [("A", "かかりやすいが、心臓の筋肉に異常は見つからない"),
               ("B1", "心筋症があるが症状はなく、心不全や血栓の危険が低い"),
               ("B2", "症状はないが、心不全や血栓の危険が高い"),
               ("C", "心不全や血栓の症状が出た。治療で症状が消えても、Cのまま"),
               ("D", "治療をしても、心不全の症状が抑えにくい")], " stg"),
        '<p class="aside">B1とB2は、おもに左心房の大きさで分けます。どの段階かは、心エコーをもとに獣医さんが判断します。</p>',
        sec("治療の流れ", "ACVIMの指針が、ステージごとに挙げている内容です。"),
        table(["ステージ", "主にすること"],
              [("B1", "ふつう、治療はすすめない。年に1回の検査で経過を見る"),
               ("B2", "血栓を防ぐ薬をすすめる。おうちで、安静時か寝ているときの呼吸数を数える"),
               ("C", "利尿薬で、肺や胸にたまった水を減らす。血栓を防ぐ薬。急に悪くなったときは、酸素を吸わせる、胸の水を抜く、など。落ち着いたあとは2〜4か月ごとの検査が目安"),
               ("D", "薬の種類を見直す。食べられることを、塩分を控えることより優先する")], " stg"),
        '<p class="aside">肥大型心筋症を治す方法は、まだありません。治療は、症状をやわらげて暮らしやすくするために行います（Cornell大学）。高血圧や甲状腺の病気が原因のときは、その治療で心臓の状態がよくなることがあります（Tufts大学、International Cat Care）。お薬の量は、このページには載せていません。</p>',
        sec("おうちでは、寝ているときの呼吸数を"),
        '<p class="intro">ACVIMの指針は、ステージB2以上の猫で、飼い主が安静時か寝ているときの呼吸数を数えることをすすめています。30秒数えて2倍にしてもかまいません。ゴロゴロ鳴いているときは数えません（Tufts大学）。</p>',
        '<p class="aside">ACVIMは、心不全の治療中の猫では1分間に30回未満を目標としています。Cornell大学とTufts大学は、安静時に35回を超えるのを、呼吸が速い目安としています。<b>何回を超えたら連絡するかは、かかりつけの獣医さんに確認してください。</b></p>',
        sec("ストレスを減らす"),
        '<p class="intro">ストレスのかかる出来事、麻酔、点滴、長く効くステロイドの注射のあとに、心不全が起こることがあります（ACVIM）。手術や注射の前には、心臓病があることをかならず伝えてください。通院そのものが負担になる子は、移動のしかたや検査の間隔も相談できます。</p>',
    ]


SRC_IVETF_DX = ("IVETF（国際獣医てんかん特別委員会）consensus proposal: diagnostic approach to epilepsy in dogs. BMC Vet Res 2015", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4552251/",
                "特発性てんかんの診断の段階、発症する年齢、休んでいるときに起こりやすいこと")
SRC_IVETF_TX = ("IVETF consensus proposal: medical treatment of canine epilepsy in Europe. BMC Vet Res 2015", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4552371/",
                "薬を始める目安、治療の目標、副作用、血液検査、急にやめない、塩分の量を変えない")
SRC_ACVIM_SZ = ("2015 ACVIM Small Animal Consensus Statement on Seizure Management in Dogs（J Vet Intern Med 2016）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4913615/",
                "薬を始める目安、MCTオイルを使った食事の試験")
SRC_MERCK_EPI = ("Merck Veterinary Manual「Epilepsy in Small Animals」", "https://www.merckvetmanual.com/nervous-system/epilepsy-in-small-animals/epilepsy-in-small-animals",
                 "きっかけについての研究、薬の副作用")
SRC_TUFTS_EPI = ("Tufts University Cummings School「10 Facts About Canine Epilepsy Revealed」", "https://vet.tufts.edu/news-events/news/10-facts-about-canine-epilepsy-revealed",
                 "ふつうは治す病気ではなく抑える病気であること、きっかけ、発作中に動かさない")
SRC_TUFTS_EPIDIET = ("Tufts University Petfoodology「Can Diet Help With My Dog's Seizures?」（2024年）", "https://sites.tufts.edu/petfoodology/2024/01/18/can-diet-help-with-my-dogs-seizures/",
                     "食事で発作が減る犬も減らない犬もいること、臭化カリウムと塩分")


def inu_tenkan_about():
    return [
        '<h2 class="h2s first">すぐ救急の病院へ行くとき</h2>',
        karte([("発作が5分を超えて続く", "命に関わる状態です（Cornell大学、IVETF）。"),
               ("24時間のうちに2回以上起きた", "群発発作と呼ばれ、これも緊急とされています（Cornell大学）。"),
               ("意識がしっかり戻らないうちに、次の発作が始まった", "時間の長さに関係なく緊急です（IVETF）。")]),
        '<p class="aside">発作が起きたときにすることと、印刷できる記録表は <a href="/inu/tenkan-kirokuhyo/">発作の記録表</a> のページにまとめています。</p>',
        sec("どんな病気か"),
        '<p class="intro"><b>てんかん</b>は、脳の神経の働きが一時的に乱れて、発作をくり返す病気です。IVETF（国際獣医てんかん特別委員会）は、はっきりした引き金のない発作が、24時間より間をあけて2回以上起こることを、実際の目安としています。</p>',
        karte([("かかる割合", "犬全体の0.6〜0.75％と見積もられています（IVETF）。"),
               ("はじめて起こる年齢", "原因の見つからない「特発性てんかん」は、6か月〜6歳ではじまることが多いとされています（Cornell大学）。"),
               ("多いとされる犬種", "ビーグル、ボーダー・コリー、ラブラドール・レトリーバー、ゴールデン・レトリーバー、ボクサーなど（Cornell大学）。どの犬種でも起こります。")]),
        sec("原因は3つに分けられます"),
        table(["分け方", "内容"],
              [("特発性", "検査をしても原因が見つからないもの。遺伝の関係が知られている犬種もある。犬の発作の原因でいちばん多い（Cornell大学）"),
               ("構造的", "脳腫瘍、頭のけが、脳の炎症や感染など、脳そのものに原因があるもの（Cornell大学）"),
               ("反応性", "低血糖、肝臓や腎臓の病気、中毒など、脳の外の問題で発作が起こるもの。もとの問題が解決すれば発作もおさまり、てんかんには含めない（IVETF、Merck Veterinary Manual）")], " stg"),
        '<p class="aside">中毒の原因として、Cornell大学はチョコレート、カフェイン、キシリトール、不凍液、殺鼠剤などを挙げています。食べたかもしれないときは、袋を持って、すぐ病院へ行ってください。</p>',
        sec("発作の様子"),
        karte([("全身の発作", "意識がなくなる、体がつっぱる、足をこぐように動かす、よだれ、鳴く、尿や便がもれる（Cornell大学）。"),
               ("体の一部の発作", "まぶたやくちびる、耳がぴくぴくする、口をカチカチさせる、ハエを追うような動き。意識があることもあり、そこから全身に広がることもあります（Cornell大学）。"),
               ("発作の前", "落ち着かない、不安そうにするなど。気づかないことも多くあります（Cornell大学）。"),
               ("発作のあと", "ぼんやりする、ふらつく、食べ物を欲しがるなど。短いことも、数時間から数日続くこともあります（Cornell大学、IVETF）。")]),
        '<p class="aside">心臓の病気による失神や、平衡感覚の異常が、発作に見えることがあります（Cornell大学）。<b>動画があると、見分ける助けになります。</b></p>',
        sec("病院で受ける検査"),
        '<p class="intro">特発性てんかんは、<b>ほかの原因がないことを確かめて</b>診断します（Cornell大学、IVETF）。</p>',
        karte([("問診と、神経の診察", "はじめての年齢、発作の様子、回数、発作と発作のあいだの様子を聞かれます。"),
               ("血液検査・尿検査", "低血糖、肝臓や腎臓の病気など、脳の外の原因を調べます。"),
               ("MRI・脳脊髄液の検査", "脳そのものに原因がないかを調べます。専門の病院で、麻酔をかけて行います。血液検査と神経の診察に異常がなければ、ここまで行わずに診断することもあります（Cornell大学）。")]),
        sec("治療の流れ"),
        karte([("薬を始める目安", "はじめての発作が1回だけなら、すぐには始めないことが多いとされています（Cornell大学）。IVETFとACVIMは、6か月のうちに2回以上起きたとき、発作が長く続いたり群発したりしたとき、発作のあとの様子が重いときなどを、始める目安に挙げています。"),
               ("使われる薬", "フェノバルビタール、臭化カリウム、ゾニサミド、レベチラセタムなど（Cornell大学）。1種類で抑えられず、2種類以上を使う犬もいます。"),
               ("目標は、発作を減らすこと", "発作がまったくなくなる犬は少なく（Cornell大学）、回数・長さ・重さを減らして、よい暮らしを保つことが目標とされています（IVETF）。"),
               ("長く続ける治療です", "多くは生涯続けます（IVETF）。"),
               ("副作用", "飲みはじめに、ぼんやりする、ふらつく、水をよく飲む、おしっこや食欲が増えるといった変化が出ることがあります。フェノバルビタールでは、多くは数週間で軽くなるとされています（IVETF）。"),
               ("定期的な血液検査", "薬が効く濃さに保たれているか、肝臓などに負担がないかを確かめます（Cornell大学、IVETF）。")]),
        '<p class="aside"><b>薬を自己判断でやめたり、量を変えたりしないでください。</b>急にやめると、発作が出ることがあります（IVETF）。お薬の量は、このページには載せていません。</p>',
        sec("食べ物について"),
        karte([("さつまいもは、てんかんに関係しますか？", "よく検索されていますが、今回調べた大学や学会の資料には、さつまいもについての記載が見つかりませんでした。よいとも悪いとも言えません。"),
               ("MCTオイルを使った食事", "薬に加えて与えた試験で、発作の回数が減ったという報告があります（ACVIM）。効く犬も効かない犬もいて、薬の代わりにはなりません（Tufts大学、Cornell大学）。始める前に、獣医さんに相談してください。"),
               ("臭化カリウムを飲んでいる子は、塩分の量を変えない", "フードやおやつが変わって塩分の量が変わると、薬の血液中の濃さが変わります（IVETF、Tufts大学）。フードを替えるときは、先に獣医さんに伝えてください。")]),
        sec("きっかけ"),
        '<p class="intro">発作は、休んでいるときや寝ているときに起こりやすいとされています（IVETF）。きっかけは資料で意見が分かれ、Tufts大学は「ほとんどの発作にきっかけはない」、Merck Veterinary Manualは「約74％に、ストレス・睡眠不足・天気の変化などの引き金があった」という研究を紹介しています。その子にきっかけがあるかは、記録を続けると見えてくることがあります。</p>',
    ]


SRC_CORNELL_DOGDM = ("Cornell Riney Canine Health Center「Diabetes in dogs」",
                     "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-information/diabetes-dogs",
                     "病気のしくみ、症状、診断、1日2回の注射と生涯の治療、ケトアシドーシスの症状")
SRC_CORNELL_DOGDM2 = ("Cornell Riney Canine Health Center「Managing canine diabetes」",
                      "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-information/managing-canine-diabetes",
                      "かかる割合、目のにごり・感染症、避妊手術、活動の多い日の相談、記録する項目")
SRC_CORNELL_CATARACT = ("Cornell Riney Canine Health Center「Canine cataracts」",
                        "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-topics/canine-cataracts",
                        "糖尿病の犬の75〜80％が1年以内に白内障になること、手術は早いほどよいこと")
SRC_AAHA_DOG26 = ("AAHA「2026 AAHA Diabetes Management Guidelines for Dogs」（2026年8月）", "https://www.aaha.org/resources/2026-aaha-diabetes-management-guidelines-for-dogs/",
                  "インスリン治療、食事の時間と量、低血糖のサインと対応、検査の間隔、記録する項目")
SRC_MERCK_DOGDM = ("Merck Veterinary Manual（飼い主向け）「Disorders of the Pancreas in Dogs」（2026年5月更新）", "https://www.merckvetmanual.com/dog-owners/hormonal-disorders-of-dogs/disorders-of-the-pancreas-in-dogs",
                   "メスに多いこと、発情とステロイドの影響、ケトアシドーシスは緊急")
SRC_WSU_DM = ("Washington State University Veterinary Teaching Hospital「Diabetes Mellitus」", "https://hospital.vetmed.wsu.edu/2022/03/17/diabetes-mellitus/",
              "犬では飲み薬がほとんど効かないこと、感染症、運動")


def inu_tonyo_about():
    return [
        '<h2 class="h2s first">すぐ病院へ連絡するとき</h2>',
        karte([("低血糖のサイン", "ぐったりする、眠そう、いつもと違う行動、ふらつく、力が入らない、ふるえる、倒れる、けいれん（AAHA）。命に関わる緊急の状態です（Merck Veterinary Manual）。"),
               ("けいれんしている・意識がはっきりしないとき", "口に指を入れず、すぐ動物病院へ行くよう書かれています（AAHA）。"),
               ("ケトアシドーシスのサイン", "元気がない、力が入らない、食べない、吐く、呼吸が苦しそう。入院が必要な緊急の状態です（Merck Veterinary Manual、Cornell大学）。")]),
        '<p class="aside">低血糖のときに家で何をするか、食べないときのインスリンをどうするかは、資料によって書き方が違います。<b>あらかじめ、かかりつけの獣医さんと決めて、紙に書いておいてください。</b></p>',
        sec("どんな病気か"),
        '<p class="intro"><b>糖尿病</b>は、血液の中の糖を使うためのインスリンが足りなくなり、血糖が高い状態が続く病気です（Cornell大学）。犬では、インスリンを作る細胞が失われていくことが多く、インスリンの注射が治療の柱になります（AAHA）。</p>',
        karte([("かかる割合", "Cornell大学は、一生のうちに最大1％の犬が糖尿病になる可能性があるとしています。"),
               ("なりやすい犬", "中年から高齢の犬に多く（AAHA）、メスはオスの2倍とされています（Merck Veterinary Manual）。"),
               ("挙げられている犬種", "ミニチュア・プードル、ダックスフンド、シュナウザー、ビーグル、サモエドなど。どの犬種でも起こります（Merck Veterinary Manual、AAHA）。"),
               ("関係のある病気や薬", "膵炎、クッシング症候群、ステロイド薬を長く使うこと。避妊していないメスでは、発情のあとのホルモンの影響で血糖が上がることがあります（Cornell大学、Merck Veterinary Manual）。")]),
        sec("よくある症状"),
        karte([("水をたくさん飲む・おしっこが増える", "家の中での失敗が増えて気づくこともあります。"),
               ("よく食べるのに、やせる", "Cornell大学が代表的なサインに挙げています。"),
               ("目が白くにごる", "白内障のサインです。急に見えにくくなることがあります（Cornell大学）。"),
               ("膀胱炎や皮膚の感染をくり返す", "糖尿病の犬は感染症にかかりやすくなります（Cornell大学、Washington州立大学）。")]),
        '<p class="aside"><b>これらは、ほかの病気でも起こります。</b>症状だけでは糖尿病かどうか分かりません。</p>',
        sec("病院で受ける検査"),
        karte([("血液検査と尿検査", "血糖が高いことと、尿に糖が出ていることの両方を確かめて診断します（AAHA）。"),
               ("フルクトサミン", "緊張で血糖が一時的に上がることがあるため、糖尿病との見分けに使うことがあります（Cornell大学）。"),
               ("ほかの病気の検査", "膀胱の感染や膵炎など、一緒に起こりやすい病気も調べます（AAHA）。")]),
        sec("治療の流れ"),
        table(["治療", "資料にある内容"],
              [("インスリンの注射", "ごはんの時間に合わせて、1日2回、皮下に打つのが基本です（Cornell大学）。種類によっては1日1回のこともあります（AAHA）。多くは生涯続けます"),
               ("食事", "栄養のバランスがとれたフードを、毎日同じ時間に、決まった量で与えます（AAHA）"),
               ("運動", "量と時間をそろえます（AAHA）。激しく動く予定の日は、前もって獣医さんに相談します（Cornell大学）"),
               ("避妊手術", "避妊していないメスでは、血糖が安定しやすくなるため、すすめられています（AAHA、Merck Veterinary Manual）"),
               ("飲み薬", "犬では、ほとんど効かないとされています（Washington州立大学）")], " stg"),
        '<p class="aside">インスリンの量は、このページには載せていません。<b>自己判断で、量や時間、ごはんを変えないでください</b>（Merck Veterinary Manual）。猫と違い、犬ではインスリンが要らなくなること（寛解）は、まれとされています（AAHA 2018年の指針、2022年更新）。</p>',
        sec("白内障に気をつける"),
        '<p class="intro">Cornell大学は、糖尿病の犬の<b>75〜80％が、診断から1年以内に白内障になる</b>としています。進むのが早く、目の中の強い炎症や緑内障につながることもあります。</p>',
        '<p class="aside">手術は早いほど結果がよいとされています（Cornell大学）。目が白い、物にぶつかるようになった、と気づいたら、早めに受診してください。</p>',
        sec("検査の間隔"),
        '<p class="intro">AAHAの2026年の指針では、インスリンの量が決まるまでは少なくとも2週間ごと、落ち着いたら3〜6か月ごとの診察が目安とされています。治療がうまくいっている目安は、水・おしっこ・食欲が増えすぎず、体重が保たれているか増えていることです。</p>',
    ]


SRC_IRIS_DOG_TX = ("IRIS「Treatment Recommendations for CKD in Dogs」（2026年）", "https://www.iris-kidney.com/s/IRIS-DOG-Treatment_Recommendations_may-2026.pdf",
                   "ステージごとの治療の内容、療法食を始める段階、血圧の確認の間隔")
SRC_IRIS_POCKET_DOG = ("IRIS「IRIS Pocket Guide to CKD」（2026年6月）", "https://www.iris-kidney.com/s/IRIS_Pocket_Guide_to_CKD_June-2026-cn6g.pdf",
                       "犬のステージ1〜4のクレアチニン・SDMA、尿たんぱくと血圧の区分")
SRC_IRIS_RISK = ("IRIS「CKD Risk Factors」", "https://www.iris-kidney.com/ckd-risk-factors", "かかる割合、関係のある病気と薬")
SRC_MERCK_CKD_DOG = ("Merck Veterinary Manual（飼い主向け）「Chronic Kidney Disease in Dogs」（2026年10月）",
                     "https://www.merckvetmanual.com/dog-owners/kidney-and-urinary-tract-disorders-of-dogs/chronic-kidney-disease-in-dogs",
                     "病気の説明、急性のものとの違い、症状、検査")
SRC_MERCK_RENAL = ("Merck Veterinary Manual「Renal Dysfunction in Dogs and Cats」（2026年10月更新）",
                   "https://www.merckvetmanual.com/urinary-system/noninfectious-diseases-of-the-urinary-system-in-small-animals/renal-dysfunction-in-dogs-and-cats",
                   "進んでいく病気であること、療法食の効果、水分のとり方、定期的に見る項目")
SRC_TUFTS_DOGTREAT = ("Tufts University Petfoodology「What Treats Can I Give My Dog With Kidney Disease?」", "https://sites.tufts.edu/petfoodology/2018/05/23/what-treats-can-i-give-my-dog-with-kidney-disease/",
                      "おやつは1日のカロリーの10％まで、リンの少ない野菜と果物、避けるおやつ")
SRC_TUFTS_PICKY = ("Tufts University Petfoodology「Picky pet prescription」", "https://sites.tufts.edu/petfoodology/2019/01/15/pickiness-for-therapeutic-diets/",
                   "食べないときに確かめること、温度の好み、薬を包む食べ物も数えること")
SRC_TUFTS_HOME = ("Tufts University Petfoodology「5 Homecooked Diet Mistakes & Misconceptions」", "https://sites.tufts.edu/petfoodology/2023/03/31/5-homecooked-diet-mistakes-misconceptions/",
                  "手作り食で材料や作り方を変えないこと")
SRC_CORNELL_REFUSE = ("Cornell Riney Canine Health Center「Refusal to eat prescription food」",
                      "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-topics/refusal-eat-prescription-food",
                      "療法食を食べないときの工夫、ウェットフード")
SRC_CORNELL_GRAPE = ("Cornell Riney Canine Health Center「Grape and raisin toxicity」（2026年10月更新）",
                     "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-information/grape-and-raisin-toxicity",
                     "ぶどう・レーズンは急な腎不全の原因、量にかかわらず緊急")
SRC_ASPCA_FOOD = ("ASPCA「People Foods to Avoid Feeding Your Pets」", "https://www.aspca.org/pet-care/aspca-poison-control/people-foods-avoid-feeding-your-pets",
                  "玉ねぎ類、キシリトール、塩分の多い食べ物")
SRC_TVP_CKDDIET = ("Today's Veterinary Practice「Dietary Guidelines for Dogs with Chronic Kidney Disease」（2024年6月更新）", "https://todaysveterinarypractice.com/nutrition/diet-dogs-ckd-chronic-kidney-disease/",
                   "療法食の中身、始めるのを避けたいとき、手作り食は専門家の設計で")


def inu_jinzo_about():
    return [
        sec("どんな病気か"),
        '<p class="intro"><b>慢性腎臓病</b>は、血液の中の老廃物をこし取る腎臓の働きが、少しずつ失われていく病気です（Merck Veterinary Manual）。数か月から数年かけて進み、気づいたときには元に戻らないことが多いとされています。</p>',
        karte([("かかる割合", "IRIS（国際獣医腎臓病研究グループ）は、犬全体の0.5〜1.0％と見積もっています。年齢とともに増えます。"),
               ("急性のものとは別の病気です", "急に起こる腎臓の障害は、一部または全部が回復することがあります。「腎不全」と言われたら、急性か慢性かを先生に確認するよう書かれています（Merck Veterinary Manual）。"),
               ("関係のあるもの", "心臓病、歯周病、尿路結石、膀胱炎、糖尿病、一部の痛み止め、以前の急性の腎障害など（IRIS）。若いうちに起こるものには、生まれつきの体質が関係することがあります。")]),
        sec("よくある症状", "Merck Veterinary Manualが飼い主向けに挙げているものです。"),
        karte([("はじめのうち", "はっきりした症状が出ない犬がほとんどです。"),
               ("早めに気づきやすい変化", "水をたくさん飲む、おしっこが増える。"),
               ("進んだとき", "吐く、元気がない、食欲が落ちる、やせる、脱水、口の中のただれ、下痢。口のにおいが強くなることもあります（IRIS）。")]),
        '<p class="aside"><b>これらは、ほかの病気でも起こります。</b>症状だけでは腎臓病かどうか分かりません。</p>',
        sec("病院で受ける検査"),
        karte([("血液検査", "クレアチニンとSDMAなど。数値が高いというだけでは、慢性腎臓病の診断にはなりません（IRIS）。"),
               ("尿検査", "おしっこの濃さと、たんぱく（UPC）を調べます。"),
               ("血圧・X線・超音波", "高血圧がないか、腎臓の形や、結石などほかの原因がないかを見ます（Merck Veterinary Manual）。")]),
        sec("ステージ（IRISの区分・犬）", "慢性腎臓病と診断されたあと、状態が落ち着いているときの数値で分けます。"),
        table(["ステージ", "クレアチニン<br><small>mg/dL</small>", "SDMA<br><small>μg/dL</small>"],
              [("1", "1.4未満", "18未満"), ("2", "1.4〜2.8", "18〜35"), ("3", "2.9〜5.0", "36〜54"), ("4", "5.0を超える", "54を超える")]),
        '<p class="aside"><b>この表は、診断のための表ではありません。</b>猫とは区切りの数値が違います。ステージは、尿たんぱく（犬はUPC 0.5を超えると「たんぱく尿あり」）と血圧の区分とあわせて決まります。</p>',
        sec("治療の流れ", "IRISが犬のステージごとに挙げている内容です。"),
        table(["ステージ", "主にすること"],
              [("1", "腎臓に負担のかかる薬の見直し。腎臓の感染や尿管の詰まりなど、治せる原因の確認。血圧と尿たんぱくの測定。新鮮な水をいつでも飲めるようにする"),
               ("2", "上に加えて、腎臓用の療法食を検討。リンを抑える（まず食事、足りなければリン吸着剤）。吐き気や食欲の低下、貧血があればその治療"),
               ("3", "上に加えて、腎臓用の療法食を与える。脱水、吐き気、貧血などをやわらげる治療の比重が大きくなる。水分を保つための輸液を続けることもある"),
               ("4", "生活の質を保つことを優先する。栄養と水分が不足しないための取り組みを強める。栄養チューブなどの検討")], " stg"),
        '<p class="aside">お薬の量、輸液の量は、このページには載せていません。血圧の治療中は、落ち着いたあとも少なくとも3か月ごとに確認するとされています（IRIS）。</p>',
        sec("食事のこと"),
        '<p class="intro">療法食の中身、おやつの選び方、食べてはいけないもの、食べないときの工夫は、<a href="/inu/jinzo/gohan-kirokuhyo/">犬の腎臓病の食事と記録表</a>にまとめました。</p>',
    ]


_RINEY = "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/"
_MERCK_OWN_H = "https://www.merckvetmanual.com/dog-owners/hormonal-disorders-of-dogs/"
SRC_CORNELL_CUSH = ("Cornell Riney Canine Health Center「Cushing's syndrome」", _RINEY + "canine-health-information/cushings-syndrome",
                    "原因の割合、症状、検査、治療の種類、薬が効きすぎたときの様子")
SRC_CORNELL_ADD = ("Cornell Riney Canine Health Center「Addison's disease」", _RINEY + "canine-health-information/addisons-disease",
                   "原因、症状、急に悪くなったとき、生涯の治療")
SRC_CORNELL_HYPO = ("Cornell Riney Canine Health Center「Hypothyroidism」", _RINEY + "canine-health-information/hypothyroidism",
                    "原因、年齢、検査、治療")
SRC_MERCK_PIT = ("Merck Veterinary Manual（飼い主向け）「Disorders of the Pituitary Gland in Dogs」", _MERCK_OWN_H + "disorders-of-the-pituitary-gland-in-dogs", "クッシング症候群の原因、犬種、症状")
SRC_MERCK_ADR = ("Merck Veterinary Manual（飼い主向け）「Disorders of the Adrenal Glands in Dogs」", _MERCK_OWN_H + "disorders-of-the-adrenal-glands-in-dogs", "アジソン病で脈が遅くなること")
SRC_MERCK_THY = ("Merck Veterinary Manual（飼い主向け）「Disorders of the Thyroid Gland in Dogs」", _MERCK_OWN_H + "disorders-of-the-thyroid-gland-in-dogs", "原因、年齢、犬種、症状、治療の効果が出るまで")
SRC_MERCK_PDH = ("Merck Veterinary Manual「Cushing Disease (Pituitary-Dependent Hyperadrenocorticism) in Animals」",
                 "https://www.merckvetmanual.com/endocrine-system/the-pituitary-gland/cushing-disease-pituitary-dependent-hyperadrenocorticism-in-animals",
                 "検査の限界、家で採った尿、糖尿病との関係、ステロイド薬はゆっくり減らすこと")
SRC_MERCK_HYPO = ("Merck Veterinary Manual「Hypothyroidism in Animals」", "https://www.merckvetmanual.com/endocrine-system/the-thyroid-gland/hypothyroidism-in-animals",
                  "T4だけでは決まらないこと、ほかの病気や薬の影響、薬が効きすぎたときの様子、検査の間隔")
SRC_AAHA_ENDO = ("AAHA「2023 Selected Endocrinopathies of Dogs and Cats Guidelines」",
                 "https://www.aaha.org/wp-content/uploads/globalassets/02-guidelines/2023-aaha-selected-endocrinopathies-of-dogs-and-cats-guidelines/resources/aaha-selected-endocrinopathies-of-dogs-and-cats-guidelines.pdf",
                 "検査と診断の考え方、具合が悪いときの薬の扱い、検査の間隔")
SRC_TRILO = ("Update on the use of trilostane in dogs（2018）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5855282/", "トリロスタンの副作用、食事と一緒に飲ませること")
SRC_IL_CUSH = ("University of Illinois「Cushing's Disease in Dogs: It's Not Normal Aging」", "https://vetmed.illinois.edu/pet-health-columns/when-aging-isnt-the-answer-cushings-disease-in-dogs/",
               "年のせいと間違えやすいこと、生涯の治療、落ち着いたあとの検査の間隔")
SRC_IL_ADD = ("University of Illinois「Understanding Addison's Disease in Dogs」", "https://vetmed.illinois.edu/pet-health-columns/addisons-disease-dogs/",
              "かかる割合、急に悪くなったとき、ストレスへの備え")
SRC_LATHAN = ("Lathan P, Thompson AL. Management of hypoadrenocorticism (Addison's disease) in dogs. Vet Med (Auckl) 2018", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6055912/",
              "年齢、症状が出たり消えたりすること、薬を抜かないこと、検査の間隔")
SRC_ADDCRISIS = ("Canine hypoadrenocorticism: Insights into the Addisonian crisis（84頭の研究）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10150554/", "急に悪くなる前にあったきっかけ")
SRC_IODINE = ("ヨウ素不足による甲状腺機能低下症の症例報告（チワワ）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC13518154/", "栄養の補いのない手作り食で起こった例")


def inu_cushing_about():
    return [
        sec("どんな病気か"),
        '<p class="intro"><b>クッシング症候群</b>（副腎皮質機能亢進症）は、副腎から出るコルチゾールというホルモンが、長いあいだ多すぎる状態です（Cornell大学）。</p>',
        table(["原因", "資料にある内容"],
              [("脳の下垂体", "およそ8〜9割。多くは小さな良性の腫瘍（Cornell大学、Merck Veterinary Manual）"),
               ("副腎の腫瘍", "およそ1〜2割。良性と悪性が半分ずつ（Cornell大学）"),
               ("ステロイド薬", "長く使った薬の影響で、同じ症状が出ることがある。目や耳、皮膚に塗る薬も含まれる（AAHA）")], " stg"),
        karte([("多い年齢と犬種", "中年から高齢の犬に多く、7〜12歳が中心です。プードル（とくにミニチュア）、ダックスフンド、ヨークシャー・テリア、ボクサーなどが挙げられています（Merck Veterinary Manual）。")]),
        sec("よくある症状"),
        karte([("水をたくさん飲む・おしっこが増える", "80〜90％の犬に見られます（Cornell大学）。夜中に起きる、家の中で失敗する、で気づくこともあります。"),
               ("食欲が増える・ハアハアする", "涼しくても、よくハアハアと息をする。"),
               ("お腹がふくらむ・筋肉が落ちる", "足が細くなり、お腹がたるんで見えます。"),
               ("毛が薄くなる・皮膚が薄くなる", "左右同じように抜けるのが特徴です。皮膚や膀胱の感染をくり返すこともあります。")]),
        '<p class="aside"><b>「年のせい」と間違えやすい病気です</b>（Illinois大学）。なお、食欲がない、吐く、下痢をする、はこの病気だけでは起こりにくく、ほかの病気や合併症を調べる必要があるとされています（AAHA）。</p>',
        sec("病院で受ける検査"),
        karte([("ホルモンの検査", "低用量デキサメタゾン抑制試験、ACTH刺激試験、尿のコルチゾール／クレアチニン比などを組み合わせます。"),
               ("1つで決まる検査はありません", "どの検査も100％正確ではありません（Merck Veterinary Manual）。結果がはっきりしないときは、3〜6か月後に調べ直すことがあります。"),
               ("家で採った尿を使うことがある", "病院での緊張で数値が上がるため、家で採るようすすめられています（Merck Veterinary Manual、AAHA）。"),
               ("超音波・CT・MRI", "原因が下垂体か副腎かを見分けるために行います。")]),
        sec("治療の流れ"),
        karte([("薬", "多くはトリロスタンという、コルチゾールを減らす飲み薬を使います（Merck Veterinary Manual）。ごはんと一緒に飲ませ、ふつうは生涯続けます。"),
               ("手術・放射線", "副腎の腫瘍では手術が第一の選択肢になりますが、危険も伴います。下垂体の腫瘍では、限られた施設で放射線や手術が行われます（Cornell大学）。"),
               ("ステロイド薬が原因のとき", "獣医さんの指示で、数週間かけて少しずつ減らします。<b>急にやめないでください</b>（Merck Veterinary Manual）。"),
               ("よくなるまで", "水や食欲の変化は数週間、皮膚や毛は数か月かかります（Cornell大学）。")]),
        '<h2 class="h2s">薬を始めたあと、すぐ連絡するとき</h2>',
        '<p class="intro"><b>食欲が落ちた、吐く、下痢、ぐったりする、力が入らない。</b>薬が効きすぎて、コルチゾールが足りなくなったサインのことがあります（Cornell大学）。AAHAは、<b>具合が悪いときはトリロスタンを飲ませない</b>よう書いています。どうするかを、前もって獣医さんに聞いておき、こうした様子があればすぐ連絡してください。</p>',
        sec("検査の間隔"),
        '<p class="intro">トリロスタンでは、始めて2週間後、その1か月後、以後3〜6か月ごとが目安です。薬が合っているかは、<b>おうちでの症状</b>がいちばんの手がかりとされています（AAHA）。</p>',
        sec("一緒に起こりやすい病気"),
        '<p class="intro">糖尿病（およそ10％・Merck Veterinary Manual）、高血圧、膀胱や皮膚の感染、血栓、胆嚢の病気が挙げられています（Cornell大学）。</p>',
    ]


def inu_addison_about():
    return [
        '<h2 class="h2s first">すぐ病院へ行くとき</h2>',
        '<p class="intro"><b>急に力が入らなくなった、激しく吐く・下痢をする、倒れた。</b>「アジソンクリーゼ」と呼ばれる緊急の状態のおそれがあり、すぐに治療が必要です（Cornell大学）。数時間から1日で命に関わることがあります（Illinois大学）。</p>',
        sec("どんな病気か"),
        '<p class="intro"><b>アジソン病</b>（副腎皮質機能低下症）は、副腎のホルモンが足りなくなる病気です。ストレスに対応するコルチゾールと、多くの場合、体の塩分を調整するアルドステロンが不足します。</p>',
        karte([("原因", "多くは、免疫が自分の副腎をこわしてしまうことによります（Cornell大学、AAHA）。長く使ったステロイド薬を急にやめたときや、クッシング症候群の薬で起こることもあります。"),
               ("かかる割合", "犬全体では0.5％未満と、まれな病気です（Illinois大学）。"),
               ("年齢と犬種", "若い犬から中年に多く、平均は4歳ごろです。スタンダード・プードル、グレート・デーン、ウェスト・ハイランド・ホワイト・テリアなどが挙げられています。雑種にも起こります。")]),
        sec("よくある症状"),
        karte([("なんとなく元気がない・食欲がない", "はっきりしない症状が、よくなったり悪くなったりします。半数近くの犬で、出たり消えたりするとされています（Lathan 2018）。"),
               ("吐く・下痢・やせる", "「お腹の弱い子」と思われていることもあります（Illinois大学）。"),
               ("ふるえる・力が入らない", "水を飲む量やおしっこが増えることもあります（Cornell大学）。"),
               ("ストレスのあとに悪くなる", "84頭の研究では、きっかけが分かった22頭のうち36％が、飼い主の留守でほかの人に世話を任せていたとき、18％が新しい動物や赤ちゃんを迎えたあとでした。")]),
        '<p class="aside">ほかの病気にとてもよく似るため、「まねの名人」とも呼ばれます。くり返す不調は、日付と一緒に記録しておくと、気づく手がかりになります。</p>',
        sec("病院で受ける検査"),
        karte([("血液検査", "ナトリウムとカリウムの値に変化が出ます。変化が出ない「非定型」が25〜30％あります（AAHA）。"),
               ("ACTH刺激試験", "診断を確かめる検査です（Cornell大学、AAHA）。"),
               ("腎臓病との見分け", "血液検査の結果が腎臓病に似ることがあります（Washington州立大学、Merck Veterinary Manual）。")]),
        sec("治療の流れ"),
        karte([("足りないホルモンを、生涯補います", "プレドニゾロンなどの飲み薬と、およそ月1回の注射（DOCP）または毎日の飲み薬（フルドロコルチゾン）を使います（Cornell大学）。治療を続ければ、多くの犬がよい状態で暮らせるとされています。"),
               ("薬を抜かない・間隔をのばさない", "自己判断で抜いたり、注射の間隔をのばしたりすると、急に悪くなることがあります（Lathan 2018）。"),
               ("ストレスのあるときの備え", "旅行、預けるとき、手術、来客、病気のときなどに、薬を一時的に増やすことがあります（AAHA、Illinois大学）。<b>どんなときに、どうするかを、前もって獣医さんと決めて書いておきます。</b>")]),
        karte([("薬が足りないサイン", "食欲がない、元気がない、吐く、下痢、血の混じった便や黒い便（AAHA）。"),
               ("ステロイド薬が多すぎるサイン", "水・おしっこ・食欲が増える、ハアハアする、毛が抜ける、筋肉が落ちる（AAHA、Merck Veterinary Manual）。")]),
        '<p class="aside">お薬の量は、このページには載せていません。どちらのサインも、気づいたら獣医さんに連絡してください。</p>',
        sec("検査の間隔"),
        '<p class="intro">注射を始めたころは、およそ10〜14日後と25日後に血液検査をします（AAHA）。落ち着いたら3〜6か月ごとが目安です（Lathan 2018）。</p>',
    ]


def inu_kojosen_about():
    return [
        sec("どんな病気か"),
        '<p class="intro"><b>甲状腺機能低下症</b>は、首にある甲状腺のホルモンが足りなくなり、体の働き全体がゆっくりになる病気です。9割以上は、甲状腺そのものがこわれたり縮んだりして起こります（Cornell大学、Merck Veterinary Manual）。</p>',
        karte([("多い年齢", "4〜10歳に多く、平均は6〜7歳です（Cornell大学）。"),
               ("多い犬", "中型から大型の犬に多く、小型犬では少ないとされています。ゴールデン・レトリーバー、ドーベルマン、ダックスフンド、コッカー・スパニエルなどが挙げられています（Merck Veterinary Manual）。")]),
        sec("よくある症状"),
        karte([("元気がない・よく寝る", "ぼんやりして見える、散歩に行きたがらない。"),
               ("食べる量は同じなのに太る", "暖かい場所を探すようになることもあります。"),
               ("毛が薄くなる", "およそ3分の2の犬に見られます（Merck Veterinary Manual）。胴体やしっぽ、鼻すじで、かゆみなく左右同じように薄くなります。刈った毛が生えそろわないことも。"),
               ("皮膚や耳の感染をくり返す", "皮膚が黒ずむこともあります。"),
               ("まれに、神経の症状", "顔の片側が下がる、ふらつくなど。")]),
        '<p class="aside"><b>これらは、年齢やほかの病気でも起こります。</b>症状だけでは分かりません。</p>',
        sec("病院で受ける検査"),
        karte([("甲状腺ホルモンの血液検査", "T4、フリーT4、TSHなどを組み合わせます。"),
               ("T4が低いだけでは決まりません", "ほかの病気があると、甲状腺に問題がなくても数値が下がります。実際より多く診断されやすい病気ともいわれています（Merck Veterinary Manual、AAHA）。"),
               ("飲んでいる薬を、すべて伝える", "ステロイド薬やてんかんの薬（フェノバルビタール）などで、数値が下がります（Merck Veterinary Manual）。")]),
        sec("治療の流れ"),
        karte([("甲状腺ホルモンを、飲み薬で補います", "レボチロキシンという薬を、ふつうは生涯続けます。"),
               ("飲ませる条件をそろえる", "空腹のときのほうがよく吸収されます。ごはんと一緒に飲ませている子は、検査の日も同じようにします（Merck Veterinary Manual、AAHA）。飲ませ方は、獣医さんの指示に合わせてください。"),
               ("よくなるまで", "元気は2週間ほどで戻りはじめ、皮膚や体重は3か月ほどかかります（Merck Veterinary Manual）。よくならないときは、診断を見直すことがあります。"),
               ("薬が多すぎるサイン", "まれですが、水やおしっこが増える、やせる、落ち着かない、ハアハアする、脈が速い、など（Merck Veterinary Manual）。")]),
        '<p class="aside">お薬の量は、このページには載せていません。</p>',
        sec("検査の間隔"),
        '<p class="intro">始めて4週間ほどで最初の検査、落ち着いたら6〜12か月ごとが目安です（AAHA）。薬を飲んでから4〜6時間後に採血するため、<b>何時に飲ませたか</b>を書いておくと役立ちます。</p>',
        sec("食べ物について"),
        karte([("さつまいもは食べてもいいですか？", "よく検索されていますが、今回調べた犬の資料には、さつまいもについての記載が見つかりませんでした。よいとも悪いとも言えません。"),
               ("キャベツや大豆は？", "動物全般の資料では、大豆やキャベツの仲間に甲状腺の働きをじゃまする成分があるとされています。加熱するとこわれ、おとなの動物で問題になることはふつう少ない、とも書かれています（Merck Veterinary Manual）。"),
               ("手作り食は、栄養の補いを忘れずに", "ビタミンとミネラルを補わない手作り食を続け、ヨウ素が足りなくなって甲状腺の働きが落ちた犬の報告があります。まれな例ですが、手作りにするときは獣医さんに相談してください。")]),
    ]


SRC_MERCK_PANC_OWN = ("Merck Veterinary Manual（飼い主向け）「Pancreatitis and Other Disorders of the Pancreas in Dogs」（2024年12月更新）",
                      "https://www.merckvetmanual.com/dog-owners/digestive-disorders-of-dogs/pancreatitis-and-other-disorders-of-the-pancreas-in-dogs",
                      "きっかけ、犬種、症状、治療、糖尿病や消化の病気につながること")
SRC_MERCK_PANC = ("Merck Veterinary Manual「Pancreatitis in Dogs and Cats」（2025年9月）", "https://www.merckvetmanual.com/digestive-system/the-exocrine-pancreas/pancreatitis-in-dogs-and-cats",
                  "検査の組み合わせ、痛みの見え方、早めに食べさせること、低脂肪の目安")
SRC_TUFTS_PANC = ("Tufts University Petfoodology「Pancreatitis: A Real Pain in the Abdomen」", "https://sites.tufts.edu/petfoodology/2020/12/01/pancreatitis/",
                  "原因が分からないことが多い、低脂肪食を続ける犬と戻せる犬")
SRC_TUFTS_FAT = ("Tufts University Petfoodology「The Skinny on Fat: Part 1」", "https://sites.tufts.edu/petfoodology/2018/03/15/the-skinny-on-fat-part-1/",
                 "フードの袋の脂肪％は重さの割合で、カロリーの割合ではないこと")
SRC_TUFTS_BLAND = ("Tufts University Petfoodology「Does My Pet Need a 'Bland Diet'?」", "https://sites.tufts.edu/petfoodology/2022/02/22/does-my-pet-need-a-bland-diet/",
                   "鶏むね肉とごはんは短い期間だけ、長く続けると栄養が足りないこと")
SRC_CRIDGE = ("Cridge H, et al. New insights into the etiology, risk factors, and pathogenesis of pancreatitis in dogs. J Vet Intern Med 2022", "https://pmc.ncbi.nlm.nih.gov/articles/PMC9151489/",
              "ゴミあさりや食卓の残り物との関係、低脂肪の目安")
SRC_PANC_ZURICH = ("膵炎で入院した犬106頭の退院後の経過（2025）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12314540/", "再検査の時期、数値だけ高く症状のない犬がいること、一時的な手作り食")
SRC_CORNELL_DIET = ("Cornell Riney Canine Health Center「Re-evaluating your dog's diet」",
                    "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-topics/re-evaluating-your-dogs-diet", "おやつの量と、低カロリーの野菜")
SRC_MERCK_TRACH = ("Merck Veterinary Manual（飼い主向け）「Tracheal Collapse in Dogs」（2024年9月更新）", "https://www.merckvetmanual.com/dog-owners/lung-and-airway-disorders-of-dogs/tracheal-collapse-in-dogs",
                   "悪くする要因、体重を減らす大切さ")
SRC_ACVS_TRACH = ("American College of Veterinary Surgeons「Tracheal Collapse」", "https://www.acvs.org/small-animal/tracheal-collapse/",
                  "犬種、検査、手術とステントの効果と合併症、たばこの煙")
SRC_IL_TRACH = ("University of Illinois「Tracheal Stents」（2026年）", "https://vetmed.illinois.edu/pet-health-columns/tracheal-stents-the-next-step-in-treating-tracheal-collapse/",
                "透視検査、ステントのあとも薬が続くこと")
SRC_TC110 = ("小型犬の気管虚脱110例の研究（2024）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11349713/", "症状の割合、咳の強さと重さは一致しないこと、薬の効き方")
SRC_STENT52 = ("気管ステントを入れた犬52頭の研究（2019）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6766514/", "ステントの合併症の割合")


def inu_suien_about():
    return [
        '<h2 class="h2s first">早めに病院へ連絡するとき</h2>',
        '<p class="intro"><b>何度も吐く、食べない、ぐったりしている、お腹を痛がる。</b>膵炎は、重いと命に関わり、入院して点滴などの治療が必要になることがあります（Merck Veterinary Manual）。早い治療が、合併症を防ぐ助けになります。様子を見ずに連絡してください。</p>',
        sec("どんな病気か"),
        '<p class="intro"><b>膵炎</b>は、食べ物を消化する酵素が膵臓の中で働きだし、膵臓そのものを傷つけてしまう病気です（Tufts大学）。急に起こるものと、長く続いてくり返すもの（慢性膵炎）があります。</p>',
        karte([("原因は分からないことが多い", "多くの犬では、はっきりした原因が見つかりません（Merck Veterinary Manual、Tufts大学）。"),
               ("関係があるとされているもの", "ゴミあさり、食卓の残り物、ふだん食べない脂っこい食べ物、太りすぎ、血液中の中性脂肪が高いこと、クッシング症候群、一部の薬など。"),
               ("多い犬種", "ミニチュア・シュナウザーにとくに多く、ヨークシャー・テリア、コッカー・スパニエル、ダックスフンド、プードルも挙げられています（Merck Veterinary Manual）。若い犬にも起こります。")]),
        sec("よくある症状"),
        karte([("急に起こったとき", "食欲がなくなる、吐く、元気がない、お腹を痛がる、下痢、脱水。"),
               ("おいのりのような姿勢", "前足を伸ばして胸を下げ、お尻を上げる姿勢は、お腹の痛みのサインとされています（Merck Veterinary Manual）。"),
               ("軽いとき・慢性のとき", "食欲が落ちる、なんとなく元気がない、ときどき下痢をする、だけのこともあります。痛みがはっきり見えない犬も多くいます。")]),
        sec("病院で受ける検査"),
        karte([("1つの検査では決まりません", "症状、血液検査、画像を組み合わせて診断します（Merck Veterinary Manual）。"),
               ("膵臓の酵素を調べる血液検査（リパーゼ）", "犬膵特異的リパーゼ（cPLI、Spec cPL）が、いちばん役立つ血液検査とされています。"),
               ("超音波・X線", "超音波は膵臓の様子を、X線はほかの病気がないかを見るために行います。")]),
        sec("治療の流れ"),
        karte([("体を支える治療が中心です", "点滴、吐き気を止める薬、痛み止め。痛そうに見えなくても、痛みがあるものとして治療します（Merck Veterinary Manual）。"),
               ("早めに食べさせる", "絶食は、吐き気が抑えられないときに限るとされています（Merck Veterinary Manual）。<b>家で自己判断の絶食はしないでください。</b>"),
               ("続けて起こるとき", "くり返す場合は、食事の見直しや、薬の追加を考えます。")]),
        sec("食事のこと"),
        karte([("低脂肪のフード", "犬の膵炎では、低脂肪の食事が大切とされています。目安は、1,000kcalあたり脂肪20g未満です（Merck Veterinary Manual）。"),
               ("袋の「脂質◯％」だけでは分かりません", "書かれているのは重さの割合です。ドライフードの脂質20％は、カロリーでは40％を超えます（Tufts大学）。低脂肪かどうかは、獣医さんに確かめてください。"),
               ("ずっと続けるかどうか", "中性脂肪が高い犬や、くり返す犬では、長く続けます。一度きりで中性脂肪も正常なら、回復後に元のフードへ戻せることもあります（Tufts大学）。"),
               ("避けたいもの", "ゴミ、食卓の残り物、脂っこい食べ物（Merck Veterinary Manual）。"),
               ("おやつ", "おやつも低脂肪のものに替えます（Merck Veterinary Manual）。一般的な量の目安は、1日のカロリーの10％ほどです（Cornell大学）。")]),
        sec("よく調べられている食べ物"),
        karte([("鶏のささみ・むね肉", "「ささみ」と書いた資料は見つかりませんでした。退院直後の食事として、皮のない鶏むね肉とごはんなどを、獣医師のもとで短い期間だけ使った研究があります。栄養が足りないので、続けるのは1〜2日ほどまでで、何週間も続けると体に害があるとされています（Tufts大学）。"),
               ("さつまいも", "膵炎の犬とさつまいもについての記載は、見つかりませんでした。よいとも悪いとも言えません。")]),
        '<p class="aside">どちらも、あげてよいかは、その子の状態で変わります。先にかかりつけの獣医さんに確認してください。</p>',
        sec("あとから気をつけること"),
        '<p class="intro">慢性膵炎が続くと、<b>糖尿病</b>や、消化の酵素が足りなくなる病気（膵外分泌不全）につながることがあります（Merck Veterinary Manual）。水をたくさん飲む、食べているのにやせる、白っぽくてゆるい便が続く、と気づいたら、相談してください。</p>',
        '<p class="aside">退院後の再検査では、数値が高いままでも、症状のない犬が多くいました（2025年の研究）。数値だけで判断せず、食欲や元気の記録と一緒に見てもらってください。</p>',
    ]


def inu_kikan_about():
    return [
        '<h2 class="h2s first">すぐ病院へ行くとき</h2>',
        '<p class="intro"><b>呼吸が苦しそう、歯ぐきや舌が青っぽい、失神した。</b>Cornell大学は、こうしたときはすぐに受診するよう書いています。</p>',
        sec("どんな病気か"),
        '<p class="intro"><b>気管虚脱</b>は、空気の通り道である気管を支える軟骨が弱くなり、つぶれて狭くなる病気です。少しずつ進み、治すことはできませんが、多くの犬は治療と暮らし方の工夫で症状を抑えられます（Cornell大学）。</p>',
        karte([("多い犬種", "ヨークシャー・テリア、ポメラニアン、プードル、チワワなどの小型犬（米国獣医外科学会）。"),
               ("年齢", "中年から高齢に多いものの、若い犬にも起こります（Illinois大学）。"),
               ("悪くする要因", "太りすぎ、心臓病、慢性気管支炎（Merck Veterinary Manual）。興奮、運動、暑さと湿気、煙、首への圧迫でも咳が出やすくなります（Cornell大学）。")]),
        sec("よくある症状"),
        karte([("ガーガーという乾いた咳", "ガチョウの鳴き声にたとえられます。110頭の研究では、98％に長引く咳がありました。"),
               ("咳が出やすい場面", "抱き上げたとき、首輪が引かれたとき、興奮したとき、食べたり飲んだりしたとき。"),
               ("息を吸うときの音", "ゼーゼーという音がすることがあります。")]),
        '<p class="aside"><b>咳の強さと、気管のつぶれ具合は、一致しませんでした</b>（110頭の研究）。咳が軽くても、検査を受ける意味があります。また、咳は心臓病や気管支炎でも出ます。<a href="/inu/shinzo/seki-kirokuhyo/">咳の記録表</a>に、ほかの原因もまとめています。</p>',
        sec("病院で受ける検査"),
        karte([("X線", "心臓や肺も一緒に見られます。ただし一瞬の写真なので、見つからないことがあります（Cornell大学）。"),
               ("透視検査", "動くX線で、息を吸うときと吐くときの気管の様子を見ます。多くは麻酔なしで行えます（Illinois大学）。"),
               ("内視鏡", "いちばんくわしく見られますが、麻酔が必要です（Cornell大学、米国獣医外科学会）。")]),
        sec("グレード"),
        table(["グレード", "気管の狭くなり方"], [("1", "およそ25％"), ("2", "およそ50％"), ("3", "およそ75％"), ("4", "ほぼ完全につぶれる")], " stg"),
        '<p class="aside">区切り方は、資料によって少し違います。</p>',
        sec("治療の流れ"),
        karte([("まずは、薬と暮らしの工夫", "咳止め、炎症をおさえる薬、気管支を広げる薬、落ち着かせる薬などを組み合わせます（Cornell大学）。"),
               ("目標は、咳を減らすこと", "110頭の研究では、治療で87％がよくなりましたが、咳がまったく出なくなったのは10％でした。"),
               ("手術・ステント", "薬で抑えられないときや、呼吸の危険があるときに考えます。気管の中に入れるステントでは95％がすぐによくなるとされています（米国獣医外科学会）。"),
               ("合併症もあります", "52頭の研究では、ステントの破損が25％、組織の増殖が19％に見られました。入れたあとも、薬の治療は続きます。よい点と危険の両方を、専門の獣医さんに聞いてください。")]),
        sec("おうちでできること"),
        karte([("首輪ではなく、ハーネスに", "首への圧迫を避けます（Cornell大学）。"),
               ("体重を減らす", "太っている犬では、とても大切とされています（Merck Veterinary Manual）。進め方は獣医さんと決めます。"),
               ("煙を避ける", "たばこの煙は、服や髪についたものも含めて避けます（米国獣医外科学会）。"),
               ("暑さと湿気を避ける", "蒸し暑い時間の散歩を避け、夏は室温にも気をつけます。"),
               ("興奮しすぎない工夫", "来客や散歩の前など、咳が出やすい場面を知っておくと備えられます。")]),
        sec("食事について"),
        '<p class="intro">気管虚脱によいとされる特別な食事やサプリメントは、今回調べた大学や学会の飼い主向け資料には見つかりませんでした。食事で大切なのは、<b>適正な体重を保つこと</b>です。<a href="/inu/calorie/">犬のカロリー計算</a>と<a href="/inu/bcs/">体型の早見表</a>が使えます。</p>',
    ]


SRC_ICC_LUT25 = ("2025 iCatCare consensus guidelines on the diagnosis and management of lower urinary tract diseases in cats（J Feline Med Surg 2025）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11816079/",
                 "原因の割合、検査、特発性膀胱炎の治療と環境の見直し、尿道の詰まり、結石")
SRC_ICC_FIC = ("International Cat Care「Feline idiopathic cystitis (FIC) in cats」（2025年11月更新）", "https://icatcare.org/articles/feline-idiopathic-cystitis-fic-in-cats",
               "きっかけになるストレス、抗生物質が要らないこと、食事の切り替え")
SRC_ICC_FLUTD = ("International Cat Care「Feline lower urinary tract disease」", "https://icatcare.org/articles/feline-lower-urinary-tract-disease", "かかる割合、なりやすい猫、症状")
SRC_MERCK_UROCAT = ("Merck Veterinary Manual「Urolithiasis in Cats」", "https://www.merckvetmanual.com/urinary-system/urolithiasis-in-small-animals/urolithiasis-in-cats",
                    "ストルバイトを溶かす食事の期間、再発を防ぐ食事")
SRC_OSU_LITTER = ("Ohio State University Indoor Pet Initiative「Litter Boxes」", "https://indoorpet.osu.edu/cats/basicneeds/litterboxes", "トイレの数、置き場所、砂、掃除")
SRC_MERCK_URODOG = ("Merck Veterinary Manual「Urolithiasis in Dogs」", "https://www.merckvetmanual.com/urinary-system/urolithiasis-in-small-animals/urolithiasis-in-dogs",
                    "ストルバイトを溶かす期間、ほかの食べ物をあげないこと、シュウ酸カルシウムの再発")
SRC_MERCK_CYST = ("Merck Veterinary Manual「Bacterial Cystitis in Small Animals」",
                  "https://www.merckvetmanual.com/urinary-system/infectious-diseases-of-the-urinary-system-in-small-animals/bacterial-cystitis-in-small-animals", "細菌性膀胱炎、くり返す膀胱炎の考え方")
SRC_ACVIM_URO = ("ACVIM Small Animal Consensus Recommendations on the Treatment and Prevention of Uroliths in Dogs and Cats（J Vet Intern Med 2016）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5032870/",
                 "溶かせる結石と溶かせない結石、取り出す方法、水分の多い食事、感染の管理")
SRC_UCD_STONE = ("犬の結石10,444個の分析（California大学Davis校、2021）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8162591/", "結石の種類の割合、性別、年齢、犬種")
SRC_TUFTS_STONE = ("Tufts University Petfoodology「Dietary treatment of bladder stones」", "https://sites.tufts.edu/petfoodology/2017/07/26/dietary-treatment-of-bladder-stones/",
                   "結晶と結石の違い、療法食が要らなくなる場合、サプリメントの注意")
SRC_TUFTS_OXTREAT = ("Tufts University Petfoodology「What Treats Can I Give my Dog with Calcium Oxalate Stones?」（2022年）", "https://sites.tufts.edu/petfoodology/2022/10/27/what-treats-can-i-give-my-dog-with-calcium-oxalate-stones/",
                     "シュウ酸カルシウム結石の犬のおやつ")


def neko_bokoen_about():
    return [
        '<h2 class="h2s first">すぐ病院へ行くとき</h2>',
        '<p class="intro"><b>何度もトイレに行くのに、出ない・少ししか出ない。</b>鳴く、陰部をしきりになめる、ぐったりする、吐く。とくに<b>オスの猫</b>では、尿道が詰まっているおそれがあります。治療しないと、2〜3日で命に関わるとされています（International Cat Care、Merck Veterinary Manual）。様子を見ずに、夜間でも連絡してください。</p>',
        '<p class="aside">いきむ姿が、便秘に見えることがあります。おしっこが出ているかどうかを、トイレの固まりで確かめてください。</p>',
        sec("猫の膀胱炎は、ほとんどが細菌のせいではありません"),
        '<p class="intro">膀胱や尿道の病気をまとめて「猫の下部尿路疾患（FLUTD）」と呼びます。1年に猫の1〜3％がかかるとされています（International Cat Care）。</p>',
        table(["原因", "割合と特徴"],
              [("特発性膀胱炎", "半分以上（55〜65％）。検査をしても原因が見つからず、ストレスが関わるとされている"),
               ("尿路結石", "10〜23％。ストルバイトとシュウ酸カルシウムで、およそ9割"),
               ("細菌の感染", "健康なおとなの猫では3％未満。高齢の猫や、腎臓病・糖尿病のある猫では増える")], " stg"),
        '<p class="aside">割合は、International Cat Careの2025年の指針によります。</p>',
        sec("なりやすい猫"),
        '<p class="intro">中年、避妊・去勢済み、太りぎみ、あまり動かない、室内だけで暮らす、ドライフードが中心、の猫に多いとされています（International Cat Care）。特発性膀胱炎では、<b>一緒に暮らす猫とのあつれき</b>が、いちばん多いストレスとされ、気づきにくいとも書かれています。</p>',
        sec("よくある症状"),
        karte([("何度もトイレに行く・少ししか出ない", "固まりが小さく、数が増えます。"),
               ("いきむ・鳴く", "おしっこのときに痛がる様子。"),
               ("血が混じる", "目で見て分からないこともあります。"),
               ("トイレ以外でする", "叱らないでください。痛みやストレスのサインのことがあります。"),
               ("お腹や陰部をなめ続ける", "毛が薄くなることもあります。")]),
        sec("血尿が出たとき"),
        '<p class="intro">赤い、ピンク、茶色っぽいおしっこは、元気があっても受診してください。猫のおしっこの症状でいちばん多いのは特発性膀胱炎ですが、結石や感染、まれに腫瘍のこともあり、<b>見た目では区別できません。</b>おしっこが出ていないときは、すぐに連絡します。</p>',
        karte([("玉ねぎ・ねぎを食べたかもしれないとき", "血液の赤い成分がこわれて、おしっこが赤くなることがあります（Merck Veterinary Manual）。すぐ連絡してください。"),
               ("治まっても、受診はする", "特発性膀胱炎の血尿は、自然に消えても、くり返しやすいとされています。"),
               ("持っていくもの", "写真、いつから、何回。採れたおしっこは、冷蔵庫に入れて早めに持っていきます。")]),
        sec("病院で受ける検査"),
        karte([("尿検査", "採ってから時間がたつと、実際にはない結晶が出ることがあります。家で採るときは、採り方と時間を病院に聞いてください。"),
               ("X線と超音波", "結石がないかを調べます。"),
               ("細菌の検査（培養）", "感染が疑われるときに行います。"),
               ("特発性膀胱炎は、消去法で診断します", "この病気を確かめられる検査はなく、結石や感染がないことを確かめて診断します（International Cat Care）。")]),
        sec("治療の流れ"),
        karte([("特発性膀胱炎", "多くは2〜7日でおさまりますが、くり返しやすい病気です。痛み止めと、暮らしの環境の見直しが中心です（2025年の指針）。細菌の感染ではないため、抗生物質は要りません（International Cat Care）。"),
               ("ストルバイト結石", "専用の療法食で、2〜5週間ほどで溶けるとされています。2〜4週間たっても変わらないときは、別の種類の結石を考えます（Merck Veterinary Manual）。"),
               ("シュウ酸カルシウム結石", "食事では溶けません。手術などで取り出します。"),
               ("尿道の詰まり", "麻酔をかけて管を入れ、詰まりを取ります。数日の入院が必要です。")]),
        sec("ストルバイトの療法食は、いつまで？"),
        '<p class="intro">終わりの時期を数字で示した資料は、見つけられませんでした。猫のストルバイトは再発しやすいため、溶けたあとも、<b>水分の多い、再発を防ぐための療法食</b>を続けることがすすめられています（Merck Veterinary Manual）。やめる・替えるは、尿検査の結果を見て獣医さんが決めます。</p>',
        '<p class="aside">療法食は、結石の種類によって逆の働きをすることがあります。<b>種類が分からないまま、自分で「尿路ケア」のフードを選ばないでください。</b></p>',
        sec("おうちでできる予防"),
        karte([("水分を増やす", "ウェットフードにする、水の器を何か所かに置く。"),
               ("トイレは「頭数＋1」個", "階ごとに置き、1日1〜2回掃除します。香りのない、細かい砂が好まれます（Ohio州立大学）。"),
               ("落ち着ける場所を作る", "高い所の休み場所、隠れられる場所、毎日の遊び。猫どうしが顔を合わせずに、ごはんやトイレに行けるようにします。"),
               ("体重を保つ", "太りすぎは、危険を高めます。"),
               ("フードの切り替えはゆっくり", "膀胱炎の症状が出ているあいだは、切り替えを避けます（International Cat Care）。")]),
    ]


def inu_bokoen_about():
    return [
        '<h2 class="h2s first">すぐ病院へ行くとき</h2>',
        '<p class="intro"><b>何度もいきむのに、出ない・ぽたぽたとしか出ない。</b>鳴く、吐く、力が入らない、お腹が張って痛がる。結石が尿道に詰まっているおそれがあり、緊急です。オスに多いとされています（Merck Veterinary Manual）。</p>',
        sec("犬の膀胱炎は、細菌によるものが多い"),
        '<p class="intro">猫と違い、犬の膀胱炎の多くは<b>細菌の感染</b>です。大腸菌がいちばん多く、メスに多く見られます（Cornell大学）。</p>',
        karte([("なりやすくなる病気など", "膀胱の結石、尿もれ、糖尿病、クッシング症候群、椎間板の病気、腎臓病など（Cornell大学）。くり返すときは、隠れた原因を調べます。"),
               ("くり返す膀胱炎", "6か月に2回以上、または1年に3回以上起こるものをいいます（Cornell大学、Merck Veterinary Manual）。")]),
        sec("よくある症状"),
        karte([("少しずつ何度もする・いきむ", "散歩中に何度も止まる、出にくそうにする。"),
               ("家の中で失敗する", "急に増えたら、しつけの問題と決めつけずに受診を。"),
               ("血が混じる・においが強い", "色の変化も手がかりになります。"),
               ("陰部をしきりになめる", "症状がほとんど出ない犬もいます。")]),
        sec("血尿が出たとき"),
        '<p class="intro">赤い、ピンク、茶色っぽいおしっこは、元気があっても受診してください。膀胱炎や結石のほか、前立腺の病気や腫瘍、血が止まりにくい病気のこともあり、<b>見た目では区別できません。</b></p>',
        karte([("避妊していないメス", "発情の出血と見分けにくいことがあります。発情のあとに元気がない、水をよく飲むときは、子宮の病気のおそれがあるので、すぐ受診してください。"),
               ("玉ねぎ・ねぎを食べたかもしれないとき", "血液の赤い成分がこわれて、おしっこが赤くなることがあります。数日たってから出ることもあります（Merck Veterinary Manual）。"),
               ("持っていくもの", "写真、いつから、出はじめか終わりか。採れたおしっこは、冷蔵庫に入れて早めに持っていきます（Merck Veterinary Manual）。")]),
        sec("病院で受ける検査"),
        karte([("尿検査と、細菌の検査（培養）", "どの細菌に、どの薬が効くかを調べます。膀胱から針で直接採ることもあります（Cornell大学）。"),
               ("X線・超音波", "結石やほかの原因がないかを見ます。")]),
        sec("膀胱炎の治療"),
        '<p class="intro">細菌に合った抗生物質と、痛みをやわらげる薬を使います（Cornell大学）。<b>症状が消えても、処方された分は指示どおりに飲みきってください。</b>前に余った薬を、自己判断で使わないようにします。</p>',
        sec("結石の種類で、治療が変わります"),
        table(["", "ストルバイト", "シュウ酸カルシウム"],
              [("原因", "多くは細菌の感染", "体質など"),
               ("多い犬", "メス（81％）", "オス（75％）、7歳以上"),
               ("食事で溶ける？", "溶ける", "溶けない"),
               ("治療", "専用の療法食と抗生物質", "取り出す")], " stg"),
        '<p class="aside">犬の結石10,444個の分析では、シュウ酸カルシウムを含むものが47％、ストルバイトを含むものが44％でした。シュウ酸カルシウムは、ポメラニアン、マルチーズ、ミニチュア・シュナウザーなどの小型犬に多く見られました（California大学Davis校）。</p>',
        karte([("ストルバイトを溶かすとき", "ふつう1〜2か月かかります（Merck Veterinary Manual）。療法食で溶けきるとは限らず、1か月ほどで小さくならないときは、別の種類を考えます。"),
               ("取り出す方法", "手術のほか、体の負担が少ない方法（水で流し出す、レーザーで砕くなど）もあります（ACVIM）。できる病院は限られるので、相談してください。")]),
        sec("ストルバイトの療法食は、いつまで？"),
        '<p class="intro">感染が原因のストルバイトでは、<b>結石がなくなり、感染も治ったあとは、療法食を続ける必要はない</b>とされています（Tufts大学、Merck Veterinary Manual）。再発を防ぐ決め手は、食事より<b>感染を防ぐこと</b>です。いつ終えるかは、尿検査と画像を見て、獣医さんが決めます。</p>',
        '<p class="aside">シュウ酸カルシウムは再発しやすく、再発を防ぐ食事は生涯続けます（Tufts大学）。</p>',
        sec("おやつ・食べ物"),
        karte([("ストルバイトを溶かしているあいだは、療法食だけ", "ほかの食べ物やおやつを足すと、溶けにくくなります（Merck Veterinary Manual）。さつまいも、野菜、果物も同じです。あげたいものがあるときは、先に獣医さんに聞いてください。"),
               ("さつまいも", "結石とさつまいもについての記載は、今回調べた資料に見つかりませんでした。"),
               ("シュウ酸カルシウムの犬では", "Tufts大学は「おやつはなしがいちばん」としたうえで、少しなら、りんご、バナナ、ブルーベリー、きゅうり、ゆでたブロッコリーなどを挙げています。ピーナッツバターは避けます。"),
               ("サプリメント", "ビタミンC・ビタミンD・カルシウムを含むものや、尿の酸性度を変えるものは、結石の危険を高めることがあります（Tufts大学）。")]),
        sec("おうちでできる予防"),
        karte([("水分を増やす", "ウェットフードにする、ドライフードに水を足す（ACVIM）。"),
               ("おしっこを我慢させない", "外へ出る機会を、こまめに作ります。"),
               ("変化に早く気づく", "回数・量・色を記録しておくと、再発に気づきやすくなります。")]),
        '<p class="aside">「尿に結晶がある」と言われても、結石があるとは限りません。感染のない犬では、ストルバイトの結晶だけなら、ふつう治療は要らないとされています（Tufts大学）。</p>',
    ]


SRC_CORNELL_DGERI = ("Cornell Riney Canine Health Center「Diarrhea」（2024年3月更新）", "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-topics/diarrhea",
                     "受診の目安、消化のよい食事、原因、検査、人の下痢止めを使わないこと")
SRC_MERCK_DGI = ("Merck Veterinary Manual（飼い主向け）「Disorders of the Stomach and Intestines in Dogs」", "https://www.merckvetmanual.com/dog-owners/digestive-disorders-of-dogs/disorders-of-the-stomach-and-intestines-in-dogs",
                 "大腸炎のときの便の様子、パルボウイルス、人用の便秘薬の危険")
SRC_MERCK_AHDS = ("Merck Veterinary Manual「Acute Hemorrhagic Diarrhea Syndrome in Dogs」", "https://www.merckvetmanual.com/digestive-system/diseases-of-the-large-intestine-in-small-animals/acute-hemorrhagic-diarrhea-syndrome-in-dogs",
                  "急に血の混じった下痢が大量に出る病気、点滴の治療、抗生物質の位置づけ")
SRC_TUFTS_CHRONIC = ("Tufts University Petfoodology「What's the Best Diet for Dogs with Chronic Diarrhea?」（2023年）", "https://sites.tufts.edu/petfoodology/2023/03/06/whats-the-best-diet-for-dogs-with-chronic-diarrhea/",
                     "長く続く下痢の原因と、食事の選び方")
SRC_CORNELL_CGERI = ("Cornell Feline Health Center「Diarrhea」", "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/diarrhea",
                     "原因、早めに受診する目安、市販薬の注意")
SRC_ICC_GERI = ("International Cat Care「Diarrhoea in cats」", "https://icatcare.org/articles/diarrhoea-in-cats", "症状、血が混じるとき、記録すること、検査と治療")
SRC_CORNELL_BENPI = ("Cornell Feline Health Center「Constipation」（2021年更新）", "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/constipation",
                     "原因、治療の種類、食物繊維の働きと注意")
SRC_ICC_BENPI = ("International Cat Care「Constipation in cats」", "https://icatcare.org/articles/constipation-in-cats", "症状、腎臓病や関節炎との関係、トイレの工夫、治療の流れ")
SRC_ICC_FLU = ("International Cat Care「Cat flu – upper respiratory infection」（2025年9月更新）", "https://icatcare.org/articles/cat-flu-upper-respiratory-infection",
               "原因のウイルス、うつり方、食べないときの工夫、治ったあとのキャリア、部屋を分けること")
SRC_CORNELL_RESP = ("Cornell Feline Health Center「Respiratory Infections」", "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/respiratory-infections",
                    "ヘルペスウイルスとカリシウイルス、真菌の感染、ワクチンの働き")
SRC_MERCK_FRDC = ("Merck Veterinary Manual「Feline Respiratory Disease Complex」", "https://www.merckvetmanual.com/respiratory-system/respiratory-diseases-of-small-animals/feline-respiratory-disease-complex",
                  "潜伏期間、症状が続く日数、人への感染")
SRC_CORNELL_DENTAL = ("Cornell Feline Health Center「Feline Dental Disease」（2017年更新）", "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/feline-dental-disease",
                      "歯肉炎・歯周炎・歯が溶ける病気の症状と治療、歯みがきの4週間の練習")
SRC_ICC_DENTAL = ("International Cat Care「Dental Disease in Cats」（2025年9月更新）", "https://icatcare.org/articles/dental-disease-in-cats", "かかる割合、歯肉炎の段階、慢性歯肉口内炎、検診の間隔")
SRC_ICC_BRUSH = ("International Cat Care「How to brush your cat's teeth」（2025年9月更新）", "https://icatcare.org/articles/how-to-brush-your-cats-teeth", "歯みがきの慣らし方、人用の歯みがき粉を使わないこと")
SRC_FCGS = ("Therapeutic Management of Feline Chronic Gingivostomatitis: A Systematic Review（Front Vet Sci 2016）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4947586/",
            "慢性歯肉口内炎の割合、抜歯をしたあとの経過")
SRC_CORNELL_FIV = ("Cornell Feline Health Center「Feline Immunodeficiency Virus (FIV)」（2021年更新）", "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/feline-immunodeficiency-virus-fiv",
                   "うつり方、3つの時期、検査、暮らしの管理、人にうつらないこと")
SRC_ICC_FIV = ("International Cat Care「Feline immunodeficiency virus (FIV)」", "https://icatcare.org/articles/feline-immunodeficiency-virus-fiv", "症状、子猫の再検査、ほかの猫との暮らし")
SRC_ICC_FELV = ("International Cat Care「Feline leukaemia virus (FeLV)」", "https://icatcare.org/articles/feline-leukaemia-virus-felv", "うつり方、感染したあとの経過、症状、管理、ワクチン")
SRC_AAFP_RETRO = ("2020 AAFP Feline Retrovirus Testing and Management Guidelines（J Feline Med Surg 2020）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11135720/",
                  "検査と再検査、ワクチンのすすめ方、半年ごとの健診、感染した猫の経過")
SRC_JP_FIV = ("An Updated Nation-Wide Epidemiological Survey of FIV Infection in Japan（J Vet Med Sci 2010）", "https://www.jstage.jst.go.jp/article/jvms/72/8/72_09-0574/_article/-char/en", "2008年の国内の、外に出る猫1,770頭の調査")
SRC_JP_RETRO = ("Recent prevalence of FCoV, FIV and FeLV infections in Japan（J Vet Med Sci）", "https://agris.fao.org/search/en/records/6472483908fd68d54600899e", "2001年の国内の、健康な猫1,358頭の調査")
SRC_CORNELL_CDS = ("Cornell Riney Canine Health Center「Cognitive dysfunction syndrome」（2025年10月更新）", "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-topics/cognitive-dysfunction-syndrome",
                   "病気のしくみ、症状、診断、治療の種類")
SRC_CORNELL_SENIOR = ("Cornell Riney Canine Health Center「Senior dog dementia」", "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-topics/senior-dog-dementia",
                      "夜の歩き回りや粗相の工夫、日課、似た症状の前庭の病気")
SRC_AAHA_CCDS = ("AAHA「First ever guidelines published for diagnosis and monitoring of canine cognitive dysfunction」", "https://www.aaha.org/trends-magazine/publications/first-ever-guidelines-published-for-diagnosis-and-monitoring-of-canine-cognitive-dysfunction/",
                 "国際的な専門家グループの指針: 2段階の診断と、3段階の重さの区分")
SRC_JP_NIGHT = ("夜間行動を主訴に行動診療科を受診した高齢犬24頭の後ろ向き調査（日本獣医師会雑誌 2022）", "https://www.jstage.jst.go.jp/article/jvma/75/11/75_e199/_article/-char/ja", "夜に鳴く・歩き回る犬に見つかった病気")
SRC_TOKYO_CCD = ("Physical signs of canine cognitive dysfunction（J Vet Med Sci 2019）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6943310/", "10歳以上の犬の飼い主への国内の調査。体の変化と認知機能不全")


SRC_ENOVAT = ("犬の急な下痢への抗生物質と栄養補助食品の効果をまとめた論文（ENOVAT、Vet J）", "https://pubmed.ncbi.nlm.nih.gov/38049062/", "軽い〜中くらいの下痢での、抗生物質の効果")
SRC_CORNELL_POISON = ("Cornell Feline Health Center「Poisons」", "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/poisons", "人の風邪薬や痛み止めによる中毒")
SRC_CORNELL_LIPID = ("Cornell Feline Health Center「Hepatic Lipidosis」", "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/hepatic-lipidosis", "食べない猫に起こる肝臓の病気")
SRC_MERCK_RHIN = ("Merck Veterinary Manual「Rhinitis and Sinusitis in Dogs and Cats」", "https://www.merckvetmanual.com/respiratory-system/respiratory-diseases-of-small-animals/rhinitis-and-sinusitis-in-dogs-and-cats", "猫風邪以外の、鼻の症状の原因")


def stool_sheet(who):
    """便の記録表（1か月分）。"""
    cols = ["回数", "かたさ<br><small>固・普・軟・水</small>", "色・血・<br>ゼリー状のもの", "吐いた<br><small>回数</small>", "食べたもの・量", "気づいたこと"]
    note = "かたさは、固い＝固、形がある＝普、形がくずれる＝軟、水のよう＝水。いきんでいた・元気がない・お薬・写真を撮った、などは右の欄に。"
    if who == "neko":
        note = note.replace("いきんでいた", "いきんでいた・鳴いた・トイレ以外でした")
    return ("便の記録表（印刷用）", "便の記録表を印刷する（A4・1か月分）", month_sheet([], cols, note))


def inu_geri_about():
    return [
        '<h2 class="h2s first">すぐ病院へ連絡するとき</h2>',
        karte([("急に、血の混じった下痢がたくさん出た", "いちごジャムのような便が急に大量に出る病気（急性出血性下痢症候群）があります。短い時間で体の水分を失うため、早い点滴が治療の中心です（Merck Veterinary Manual）。"),
               ("黒いタールのような便", "胃や腸の上のほうなどで出血しているおそれがあります（Cornell大学）。"),
               ("吐いている・食べない・ぐったりしている", "下痢と一緒に吐くと、脱水が早く進みます（Cornell大学）。"),
               ("子犬や、ワクチンが済んでいない犬", "命に関わるパルボウイルス感染症のことがあります（Merck Veterinary Manual）。ほかの犬にうつるので、病院に入る前に電話で伝えてください。")]),
        '<p class="aside">鮮やかな血が少しだけのときも、Cornell大学は受診をすすめています。元気があっても、便の写真を撮って相談してください。</p>',
        sec("元気で食欲もあるとき"),
        '<p class="intro">犬の下痢の多くは軽く、自然におさまるとされています（Cornell大学）。元気も食欲もいつもどおりなら、新しい水をいつでも飲めるようにして、便の様子を見ます。<b>2日ほどたってもおさまらないとき</b>は、受診してください。</p>',
        '<p class="aside">子犬、シニア犬、持病のある犬、お薬を飲んでいる犬は、日数を待たずに、早めに相談してください。</p>',
        sec("便の様子と、考えられること"),
        karte([("少しずつ何度も。ゼリー状のものや、赤い血が混じる", "大腸が炎症を起こしているときに見られます。いきむ、がまんできない、も特徴です。"),
               ("黒いタール状", "胃や小腸など、上のほうの出血のおそれがあります。"),
               ("やせてきた・吐く", "大腸より、小腸の病気で見られやすい様子です。"),
               ("急に、血の混じった水のような便が大量に", "急性出血性下痢症候群やパルボウイルスなどが考えられます。すぐ病院へ連絡してください。")]),
        '<p class="aside">Merck Veterinary ManualとCornell大学の資料によります。便の見た目だけでは、原因は決められません。</p>',
        sec("よくある原因"),
        karte([("食べたもの", "拾い食い、食べ慣れないもの、おやつの食べすぎ、フードの急な切り替え。"),
               ("ストレス", "ペットホテル、通院、引っ越しなど（Cornell大学）。"),
               ("寄生虫・ウイルス・細菌", "便の検査で調べます。"),
               ("ほかの病気", '<a href="/inu/suien/">膵炎</a>、<a href="/inu/addison/">アジソン病</a>、肝臓の病気、異物、腫瘍など（Cornell大学）。くり返すときは、隠れた病気がないかを調べます。')]),
        sec("下痢のときの食事"),
        karte([("元気な犬の軽い下痢なら", "Tufts大学は、獣医師と相談したうえでの短い期間の例として、白いごはんと、皮と骨を除いた鶏むね肉（2対1）を挙げています。油や味つけはなし。脂の多い肉は避けます。"),
               ("長く続けない", "栄養がかたよるため、数日でふだんのフードに戻します（Tufts大学）。2〜3日でよくならなければ受診を（Cornell大学）。"),
               ("フードを替えたばかりなら", "いったん元のフードに戻し、便が固まってから、1〜2週間かけて替えます（Cornell大学）。"),
               ("さつまいも・ヨーグルト", "下痢のときにすすめる記載は、今回調べた資料に見つかりませんでした。あげる前に、獣医さんに聞いてください。")]),
        '<p class="aside">絶食については、12〜24時間あけてから食べさせる方法が紹介されている資料もあります（Cornell大学）。ただ、子犬や小型犬、糖尿病など持病のある犬では危険なことがあります。<b>自己判断で食事を抜かず、電話で確認してください。</b></p>',
        sec("病院で受ける検査と治療"),
        karte([("便の検査", "寄生虫などを調べます。便を持っていくと役立ちます（Cornell大学）。"),
               ("X線・血液検査", "異物や、全身の病気が疑われるときに行います。"),
               ("治療", "消化のよい療法食、整腸剤、吐き気止め、点滴など、原因と様子に合わせて選びます。"),
               ("抗生物質", "軽い〜中くらいの急な下痢では、抗生物質を使っても経過はほとんど変わらないとされています（複数の試験をまとめた論文）。使うかどうかは獣医さんが決めます。")]),
        sec("長く続く・くり返す下痢"),
        '<p class="intro">数週間から数か月続く下痢は、慢性の下痢として原因を調べます。寄生虫、腸の炎症、脂肪の多い食事が合わないことなどがあり、<b>食物アレルギーは、むしろ少ない原因</b>とされています（Tufts大学）。脂肪を減らす、食物繊維を増やすなど、合う食事は犬によって違うので、食べたものと便の記録が手がかりになります。</p>',
    ]


def neko_geri_about():
    return [
        '<h2 class="h2s first">すぐ病院へ連絡するとき</h2>',
        karte([("食べない・ぐったりしている・吐いている", "下痢が1〜2日より長く続き、こうした様子もあるときは、できるだけ早く受診するよう書かれています（Cornell大学）。"),
               ("血がたくさん出た・黒いタールのような便", "黒い便は、腸の上のほうの出血のおそれがあります（International Cat Care）。"),
               ("水のような便が何度も出る", "脱水が進みます。"),
               ("子猫や、ワクチンが済んでいない猫", "猫汎白血球減少症など、重い感染症のことがあります。待たずに連絡してください。")]),
        sec("血が少し混じるとき"),
        '<p class="intro">International Cat Careは、大量でなければ、血が混じっただけで緊急とは限らないとしたうえで、<b>病院で診てもらう必要はある</b>と書いています。便の写真を撮って、予約を取ってください。</p>',
        sec("元気はあるとき"),
        '<p class="intro">猫の下痢の多くは短い期間でおさまります（Cornell大学）。始まったばかりで軽く、元気も食欲もあるなら、様子を見ることもあります。<b>数日続くとき</b>は受診してください（International Cat Care）。</p>',
        '<p class="aside">猫は、食べない状態が続くと、肝臓の病気（肝リピドーシス）を起こすことがあります（Cornell大学）。食欲が落ちたら、下痢が軽くても早めに連絡してください。</p>',
        sec("よくある原因"),
        karte([("フードの急な切り替え", "数日の下痢になることがあります（Cornell大学）。"),
               ("ストレス", "長い移動、病院やホテルでの宿泊など（Cornell大学）。"),
               ("寄生虫や感染症", "子猫や、保護したばかりの猫では、とくに便の検査が役立ちます。"),
               ("腸の病気", "腸の炎症やリンパ腫など。"),
               ("腸以外の病気", '<a href="/neko/kojosen/">甲状腺機能亢進症</a>、<a href="/neko/jinzo/">腎臓病</a>、肝臓の病気など（Cornell大学）。シニアの猫で続くときは、血液検査で調べます。')]),
        sec("病院で受ける検査"),
        karte([("便の検査", "寄生虫や、原因になる細菌などを調べます。"),
               ("血液検査・尿検査", "ほかの病気や、ビタミンB12の不足がないかを見ます。"),
               ("食事を替えて試す", "フードを替えて、便が変わるかを見ます。"),
               ("X線・超音波・内視鏡", "長く続くときに、腸の様子を調べます。")]),
        '<p class="aside">検査の内容は、International Cat Careの資料によります。</p>',
        sec("治療と、おうちでできること"),
        karte([("消化のよい食事", "原因にかかわらず役立つことが多いとされています。種類は獣医さんと相談します（International Cat Care）。"),
               ("水分", "いつでも飲めるようにします。重いときは、病院で点滴をします。"),
               ("整腸剤", "腸内の細菌を整えるもので、役立つことがあるとされています（International Cat Care）。猫用のものを、病院で相談してください。"),
               ("人の下痢止めは使わない", "市販の薬には、猫に害のあるものがあります（Cornell大学）。"),
               ("トイレを分ける", "多頭飼いでは、どの子の便かが分かり、うつる病気を広げにくくなります。")]),
    ]


def neko_benpi_about():
    return [
        '<h2 class="h2s first">先に、おしっこが出ているかを確かめます</h2>',
        '<p class="intro">トイレで何度もいきむ姿は、便秘にも、<b>おしっこが出ない緊急の状態</b>にも見えます（International Cat Care）。おしっこの固まりがない、少ししか出ない、とくにオスの猫では、尿道が詰まっているおそれがあります。夜間でも、すぐ病院に連絡してください。くわしくは<a href="/neko/bokoen/">猫の膀胱炎・尿路結石</a>へ。</p>',
        karte([("便秘でも、早めに受診するとき", "いきんでも出ない、痛がって鳴く、食べない、吐く、元気がない。"),
               ("水のような便が少しだけ出る", "固い便がたまり、そのすき間から液だけが出ていることがあります。下痢と間違えやすい様子です（International Cat Care）。")]),
        sec("何日出なかったら便秘？"),
        '<p class="intro">「◯日出なければ受診」と日数を示した大学や学会の資料は、見つけられませんでした。全米猫獣医師協会（AAFP）の指針は、平均的な猫のうんちを<b>1日1回</b>としています。大事なのは、ふだんとの違いです。回数が減った、小さく固い、いきむ、のどれかがあれば、日数を待たずに相談してください。</p>',
        sec("よくある症状"),
        karte([("トイレにいる時間が長い・いきむ", "砂を何度も掘ることもあります。"),
               ("小さくて固い、乾いた便", "出る回数も減ります。"),
               ("出すときに鳴く", "痛みのサインです。"),
               ("食欲が落ちる・吐く", "重くなったときに見られます。")]),
        sec("よくある原因"),
        karte([("水分が足りない", '<a href="/neko/jinzo/">慢性腎臓病</a>の猫は、尿が増えて軽い脱水になりやすく、便秘につながります（International Cat Care）。'),
               ("関節の痛み", "シニアの猫では、トイレをまたぐ、しゃがむのがつらくて、がまんしていることがあります。"),
               ("トイレが気に入らない", "汚れている、うるさい場所にある、砂が合わない、ほかの猫と取り合いになる。"),
               ("飲みこんだ毛や異物", "腸の中で便が通りにくくなります（Cornell大学）。"),
               ("骨盤のけが・神経の病気・お薬の影響", "原因が見つからないことも多くあります（Cornell大学）。")]),
        sec("病院で受ける検査と治療"),
        karte([("検査", "お腹を触る、X線、血液検査と尿検査で、たまり具合と原因を調べます。"),
               ("便をやわらかくする薬・腸を動かす薬", "種類と量は、獣医さんが決めます。"),
               ("浣腸", "病院で行います。鎮静が要ることもあります（Cornell大学）。"),
               ("たまった便を取り出す", "重いときは、入院して点滴をし、麻酔をかけて取り出します（International Cat Care）。"),
               ("手術", "腸が広がったまま動かなくなる「巨大結腸症」で、薬や食事では抑えられないときに考えます。")]),
        '<p class="aside"><b>人用の便秘薬や浣腸を、自己判断で使わないでください。</b>人用の便秘薬は、動物、とくに猫にはとても危険なことがあります（Merck Veterinary Manual）。</p>',
        sec("おうちでできること"),
        karte([("水分を増やす", "ウェットフードにする、水の器を何か所かに置く。"),
               ("トイレを入りやすくする", "ふちの低いもの、やわらかい砂、静かな場所。数を増やし、こまめに掃除します。"),
               ("食物繊維", "増やすと役立つ猫もいますが、種類と量によっては、便が減らない、ゆるくなるなど、逆に働くこともあります（Cornell大学）。療法食も含めて、獣医さんに相談してください。"),
               ("オリーブオイル・お腹のマッサージ", "便秘にすすめる記載は、今回調べた資料に見つかりませんでした。油を口に流しこむと、気管に入る危険もあります。試す前に獣医さんに聞いてください。")]),
    ]


def neko_kaze_about():
    return [
        '<h2 class="h2s first">すぐ病院へ連絡するとき</h2>',
        karte([("口を開けて息をする・呼吸が苦しそう", "肺炎などのおそれがあります。夜間でも連絡してください。"),
               ("食べない・飲まない", "においが分からず、のどや口も痛むため、食べなくなります。入院が要ることもあります（International Cat Care）。"),
               ("目が開かない・目を痛がる", "ヘルペスウイルスでは、目の表面に傷ができることがあります。"),
               ("子猫・シニアの猫・持病のある猫", "重くなりやすいとされています（International Cat Care）。")]),
        sec("猫風邪とは"),
        '<p class="intro">くしゃみ・鼻水・目やになどが出る感染症を、まとめて「猫風邪」と呼びます。9割以上は、<b>猫ヘルペスウイルス</b>か<b>猫カリシウイルス</b>、またはその両方によるとされています（International Cat Care）。</p>',
        table(["", "猫ヘルペスウイルス", "猫カリシウイルス"],
              [("出やすい症状", "くしゃみ、鼻水、強い結膜炎、目の傷", "口や舌の潰瘍、よだれ。足を引きずることも"),
               ("治ったあと", "ほとんどの猫で体に残り、ストレスなどでまた出ることがある", "しばらくウイルスを出すが、多くは数か月でいなくなる"),
               ("物についたウイルス", "2日ほど残ることがある", "10日ほど残ることがある")], " stg"),
        '<p class="aside">International Cat Careの資料によります。症状だけで、どちらかを見分けるのは難しいとされています（Merck Veterinary Manual）。</p>',
        sec("くしゃみだけのとき"),
        '<p class="intro">たまに1〜2回で、元気も食欲もあり、鼻水や目やにがないなら、ほこりやにおいの刺激のこともあります。<b>続く、増えてくる、鼻水に色がつく、血が混じる、片方の鼻だけから出る</b>ときは、受診してください。歯の根元の膿、鼻の中の異物やできもの、真菌の感染など、猫風邪以外のこともあります（Merck Veterinary Manual）。</p>',
        '<p class="aside">猫風邪が重かったあと、鼻の中が傷ついて、鼻水やくしゃみが長く続くこともあります（International Cat Care）。</p>',
        sec("どのくらいで治る？"),
        '<p class="intro">うつってから2〜6日で症状が出て、軽ければ<b>5〜10日</b>、重いと<b>6週間</b>ほど続くことがあるとされています（Merck Veterinary Manual）。多くは回復しますが、食べない状態が続くと治りが遅くなります。</p>',
        sec("病院での治療"),
        karte([("楽にする治療が中心", "痛み止め、点眼薬、点滴、鼻づまりをやわらげる吸入など。重いときは、抗ウイルス薬を使うこともあります（International Cat Care）。"),
               ("抗生物質", "ウイルスには効きません。細菌の感染が重なったときに使います。"),
               ("検査", "症状から診断することが多く、必要なら、のどや目をぬぐってウイルスを調べます。")]),
        sec("おうちでできること"),
        karte([("目と鼻をふく", "ぬるま湯でしめらせたコットンで、やさしく。目と鼻で別のものを使います。"),
               ("においの立つ食事", "やわらかいフードを少し温めると、食べやすくなります（International Cat Care）。"),
               ("暖かく、静かな場所で休ませる", "体を冷やさないようにします。"),
               ("人の風邪薬は飲ませない", "風邪薬や痛み止めによる中毒が、猫でよく起きています（Cornell大学）。")]),
        sec("ほかの猫・人にうつる？"),
        karte([("ほかの猫には、うつります", "くしゃみのしぶき、食器、手や服からもうつります。症状のある猫は部屋を分け、食器とトイレも別にします（International Cat Care）。"),
               ("人には", "猫ヘルペスウイルスと猫カリシウイルスは、人への危険は知られていません。猫のクラミジアによる人の結膜炎は報告があるので、目やにに触れたら手を洗ってください（Merck Veterinary Manual）。"),
               ("予防はワクチン", "感染を完全には防げませんが、重くなるのを防ぐ効果があります。すべての猫にすすめられています（Cornell大学）。")]),
    ]


def neko_konaien_about():
    return [
        '<h2 class="h2s first">早めに受診するとき</h2>',
        '<p class="intro"><b>食べたそうなのに食べない、よだれが出る、口を前足でこする、食べる途中で鳴く。</b>口の強い痛みのサインです。まったく食べないときは、その日のうちに連絡してください。</p>',
        '<p class="aside">猫は痛みを隠すため、重い歯の病気があっても、症状がほとんど見えないことがあります（International Cat Care）。</p>',
        sec("口の病気は、大きく4つ"),
        table(["病名", "どんな病気か"],
              [("歯肉炎", "歯ぐきの炎症。歯ぐきのふちが赤くなる。軽いうちなら、元に戻せる"),
               ("歯周病（歯周炎）", "歯を支える組織が壊れる。元には戻らず、歯がぐらつく、抜ける"),
               ("慢性歯肉口内炎", "炎症が歯ぐきを越えて、口の奥まで広がる。とても痛い"),
               ("歯の吸収病巣", "歯が内側から溶ける。猫の3〜7割に見られるとされる")], " stg"),
        '<p class="aside">Cornell大学とInternational Cat Careの資料によります。3歳以上の猫の最大85％に、何らかの歯の病気があると考えられています（International Cat Care）。</p>',
        sec("猫の口内炎（慢性歯肉口内炎）"),
        '<p class="intro">はっきりした原因は分かっていません。口の中の細菌やウイルスに、<b>免疫が強く反応しすぎる</b>ことが関わると考えられています。猫カリシウイルスや<a href="/neko/aids-hakketsubyo/">猫エイズ（FIV）</a>と関係することもあります（International Cat Care）。報告によって、猫の0.7〜12％に見られます。</p>',
        sec("よくある症状"),
        karte([("口臭が強くなった", "歯ぐきの赤み、出血も手がかりです。"),
               ("食べ方が変わった", "ドライフードを嫌がる、首をかしげて食べる、口からこぼす。"),
               ("よだれ・口をこする", "よだれに血が混じることもあります。"),
               ("毛づくろいが減った・やせてきた", "口の痛みで、体をなめなくなります。")]),
        sec("病院で受ける検査"),
        karte([("口の中の診察", "くわしく見るには、麻酔や鎮静が必要なことがあります。"),
               ("歯のX線", "歯ぐきの下に隠れた病気は、見た目では分かりません。"),
               ("ウイルスの検査", "猫エイズ・猫白血病・カリシウイルスの検査をすすめられることがあります。"),
               ("血液検査", "腎臓病や糖尿病など、口の病気に関わる病気がないかと、麻酔の前の確認のために行います。")]),
        sec("治療の流れ"),
        karte([("歯石を取る（スケーリング）", "麻酔をかけて、歯ぐきの下まできれいにします。固まった歯石は、歯みがきでは取れません。"),
               ("抜歯", "歯周病が進んだ歯や、溶けて痛む歯は抜きます。"),
               ("口内炎の薬", "痛み止めや、免疫の反応を抑える薬などを使います。抗生物質だけで歯肉炎がよくなるという根拠は、ほとんどないとされています（Cornell大学）。"),
               ("口内炎の抜歯", "薬で抑えられないときなどに、奥歯すべて、または全部の歯を抜く治療があります。")]),
        sec("口内炎の抜歯で、よくなる？"),
        '<p class="intro">研究をまとめた論文（2016年）で紹介されている3つの報告では、抜歯のあと、完全によくなった猫が28〜60％、大きくよくなった猫を合わせると、およそ7〜8割でした。<b>残りの2〜3割は、あまり変わらないか、ぶり返しています。</b>よくなるまでに時間がかかることもあります。</p>',
        '<p class="aside">歯をすべて抜いても、猫はとてもよく慣れるとされています（International Cat Care）。迷うときは、歯科にくわしい病院で意見を聞く方法もあります。</p>',
        sec("おうちでできること"),
        karte([("食べやすくする", "ウェットフードにする、少し温める、平たい皿にする。"),
               ("歯みがき", "毎日できるのが理想です。猫用の歯みがき粉を使い、なめさせるところから、数週間かけて慣らします。<b>人用は使わないでください。</b>"),
               ("痛みがあるあいだは、歯みがきをしない", "先に治療をして、始める時期を獣医さんに聞きます。"),
               ("健診", "年に1回、口の病気をしたことがある猫は3〜6か月ごとに、口を診てもらうようすすめられています（International Cat Care）。")]),
    ]


def neko_retro_about():
    return [
        '<h2 class="h2s first">陽性と言われたら、まず知っておきたいこと</h2>',
        karte([("人には、うつりません", "猫エイズウイルス（FIV）も猫白血病ウイルス（FeLV）も、病気を起こすのは猫の仲間です。"),
               ("1回の検査で決まらないことがあります", "とくに子猫や、元気な猫の陽性では、もう一度調べるようすすめられています（AAFP）。"),
               ("陽性だけで、できることがなくなるわけではありません", "AAFPの指針は、適切な世話を続ければ、とくに猫エイズでは、ほかの猫と変わらない長さを生きる猫もいるとしています。")]),
        sec("猫エイズと猫白血病の違い"),
        table(["", "猫エイズ（FIV）", "猫白血病（FeLV）"],
              [("おもなうつり方", "けんかの咬み傷", "毛づくろい、食器やトイレの共有、咬み傷、母猫から"),
               ("かかりやすい猫", "外に出る、去勢していないオス", "子猫・若い猫。大人になるほど、感染が続きにくい"),
               ("感染したあと", "何年も症状が出ないことが多い", "打ち勝つ猫、体にひそむ猫、感染が続く猫に分かれる"),
               ("起こりやすいこと", "口内炎、くり返す感染症", "貧血、リンパ腫、感染症"),
               ("ワクチン", "国内で受けられるかは、病院に確認を", "ある。子猫と、外に出る猫などにすすめられる")], " stg"),
        '<p class="aside">Cornell大学、International Cat Care、AAFP（全米猫獣医師協会）の2020年の指針によります。</p>',
        sec("どのくらいの猫が感染している？"),
        '<p class="intro">国内の2008年の調査では、<b>外に出る猫</b>1,770頭のうち、23.2％が猫エイズに陽性でした。2001年に健康な猫1,358頭を調べた報告では、猫エイズ14.1％、猫白血病5.6％でした。どちらも古い調査で、今の割合を示すものではありません。</p>',
        sec("猫エイズ（FIV）の経過"),
        karte([("感染してすぐ", "1〜3か月ごろに、熱やリンパ節の腫れが出ることがあります。軽くて気づかないことも多いとされています。"),
               ("症状のない時期", "数か月から何年も続きます。この時期のまま過ごす猫もいます。"),
               ("免疫が弱くなる時期", "<a href=\"/neko/konaien/\">口内炎</a>、皮膚や鼻、目の感染をくり返す、やせるなどの症状が出ます。")]),
        '<p class="aside">Cornell大学の資料によります。</p>',
        sec("猫白血病（FeLV）の経過"),
        '<p class="intro">ウイルスに触れても、免疫が打ち勝つ猫もいます。感染が続く「進行性感染」になると、貧血やリンパ腫など、重い病気になる危険が高くなります。<b>猫エイズより、病気の進み方が早いことが多い</b>ので、健診と早めの受診が大切です（International Cat Care、AAFP）。</p>',
        sec("検査の受け方"),
        karte([("病院の血液検査", "少しの血液で、両方を同時に調べられます。"),
               ("子猫が猫エイズ陽性だったとき", "母猫からもらった抗体に反応しているだけのことがあります。生後6か月を過ぎても陽性なら、感染していると考えます（Cornell大学）。"),
               ("感染したかもしれない直後", "まだ陽性に出ないことがあります。猫エイズでは、60日以上あけて、もう一度調べます（AAFP）。"),
               ("猫エイズのワクチンを打ったことがある猫", "感染していなくても、陽性に出ることがあります。接種歴を伝えてください。")]),
        sec("陽性の猫との暮らし"),
        karte([("室内で暮らす", "ほかの猫にうつさないためと、ほかの病気をもらわないためです。"),
               ("避妊・去勢をする", "けんかと、感染の広がりを減らします。"),
               ("生の肉・卵をあげない", "食べ物からの感染を避けます。"),
               ("健診は半年に1回", "口の中、リンパ節、体重をよく診てもらいます。血液検査は、猫エイズで年1回、猫白血病で半年に1回が目安です（AAFP）。"),
               ("いつもと違えば、早めに受診", "感染症が長引きやすいため、様子を見すぎないことが大切です。")]),
        sec("ほかの猫と一緒に暮らせる？"),
        '<p class="intro">まず、全員の検査を受けます。<b>猫エイズ</b>は、けんかをしない落ち着いた関係なら、うつる危険は低いとされています（Cornell大学）。ただし、分けて暮らすのが理想です。<b>猫白血病</b>は、毛づくろいや食器の共有でもうつるため、部屋を分け、陰性の猫にはワクチンを相談します。</p>',
    ]


def inu_ninchi_about():
    return [
        '<h2 class="h2s first">急に始まったときは、認知症と決めつけないで</h2>',
        '<p class="intro">認知症（認知機能不全症候群）は、<b>ゆっくり進む</b>病気です。急に立てない、首がかたむく、目が左右に揺れる、ぐるぐる回る、けいれんする、ときは、前庭（バランス）の病気や脳の病気など、別の原因が考えられます。すぐ病院に連絡してください。</p>',
        sec("どんな病気か"),
        '<p class="intro">年をとるにつれて、脳の神経の細胞が少しずつ減り、働きが落ちていく病気です（Cornell大学）。「年のせい」と思われて、気づかれにくいとされています。国内で10歳以上の犬の飼い主に聞いた調査では、<b>16歳以上</b>でとくに多く見られました。</p>',
        sec("症状の6つの手がかり", "英語の頭文字から「DISHAA（ディーシャ）」と呼ばれ、獣医師も使う見かたです。"),
        karte([("迷う", "部屋のすみから出られない、慣れた場所で迷う、ぼんやり宙を見る。"),
               ("人や動物との関わりが変わる", "急に甘える、避ける、家族が分からない様子。"),
               ("眠りが変わる", "夜に歩き回る・鳴く、昼によく眠る。家族が最初に気づくことの多い変化です。"),
               ("粗相が増える", "できていたトイレを失敗する。"),
               ("動き方が変わる", "遊ばなくなる、落ち着かず歩き続ける。"),
               ("不安・覚えていたことを忘れる", "こわがる、怒りっぽくなる、合図が通じない。")]),
        '<p class="aside">同じ国内の調査では、目が見えにくい、においが分かりにくい、ふるえる、ふらつく、も認知機能不全と関係していました。</p>',
        sec("夜鳴き・夜の歩き回りは、体の病気のことも"),
        '<p class="intro">国内で、夜の行動に困って受診した高齢犬24頭を調べた報告では、認知機能不全が原因とされたのは約5割でした。一方、<b>8割以上に体の病気</b>が見つかり、皮膚の病気、腫瘍、<a href="/inu/cushing/">クッシング症候群</a>などがありました。原因の病気を治療して、夜の行動がなくなった犬も約2割いました。</p>',
        '<p class="aside">痛みや、トイレに行きたいだけのこともあります。夜鳴きが始まったら、まず体の検査を受けてください。</p>',
        sec("病院で受ける検査"),
        karte([("飼い主の話と、症状の記録", "診断の中心になります。動画がとても役立ちます。"),
               ("体の診察・血液検査・尿検査", "関節の痛み、目や耳の衰え、膀胱炎、ホルモンの病気など、似た症状の原因を調べます。"),
               ("MRI", "脳腫瘍などを見分けるために行うことがあります。国際的な専門家の指針でも、症状と経過からの診断と、MRIなどを加えた診断の2段階が示されています（AAHA）。")]),
        sec("治療の流れ"),
        '<p class="intro">治す方法は見つかっていませんが、早く始めると、進み方をゆるやかにし、暮らしやすくできるとされています（Cornell大学）。</p>',
        karte([("食事", "脳の働きを支える成分を加えた療法食があります。"),
               ("薬", "症状に合わせて、進行をゆるやかにする薬や、不安・眠りの薬を使うことがあります。国内で使える薬は、獣医さんに聞いてください。"),
               ("サプリメント", "研究は少なく、ほかの薬との飲み合わせもあるため、始める前に相談します。"),
               ("ほかの病気の治療", "関節の痛みや太りすぎを一緒に治療することも、大切とされています（Cornell大学）。")]),
        sec("おうちでできること"),
        karte([("日課を変えない", "ごはんと散歩の時間をそろえます。家具や寝床、水の場所も動かしません。"),
               ("夜は足もとを明るく", "常夜灯をつけると、すみで動けなくなりにくくなります。階段はふさぎます。"),
               ("寝る前に、もう一度散歩", "よく眠れる犬もいます（Cornell大学）。"),
               ("においを使った遊び", "においをかぐ散歩、おやつ探し。昼間に、無理のない刺激を。"),
               ("粗相は叱らない", "外に出る回数を増やし、必要ならおむつも。皮膚が汚れたままにならないようにします。"),
               ("迷子の備え", "首輪の連絡先と、マイクロチップの登録を確かめておきます。")]),
        sec("家族が眠れないとき"),
        '<p class="intro">夜の世話が続くと、家族の体も持ちません。<b>「眠れていない」と、そのまま獣医さんに伝えてください。</b>薬の調整や、日中の預かり、老犬ホームなど、相談できることがあります。人用の睡眠薬を飲ませるのは危険です。</p>',
    ]


SRC_CORNELL_CHAKU = ("Cornell Feline Health Center「Vomiting」（2021年更新）", "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/vomiting",
                     "受診の目安（週に1回より多い、ほかの症状がある）、原因、検査と治療")
SRC_CORNELL_HAIR = ("Cornell Feline Health Center「The Danger of Hairballs」", "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/danger-hairballs",
                    "毛玉を吐く頻度、大きさ、腸に詰まるとき、ブラッシング")
SRC_JFMS_HAIR = ("Hair Balls in Cats: A normal nuisance or a sign that something is wrong?（J Feline Med Surg 2013）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10816490/", "よく毛玉を吐く猫に隠れている病気、長毛と短毛の違い")
SRC_MERCK_VOMC = ("Merck Veterinary Manual（飼い主向け）「Vomiting in Cats」", "https://www.merckvetmanual.com/cat-owners/digestive-disorders-of-cats/vomiting-in-cats", "嘔吐と吐き戻しの違い、くわしい検査が必要なとき")
SRC_ICC_LILY = ("International Cat Care「Lily poisoning in cats」", "https://icatcare.org/articles/lily-poisoning-in-cats", "ユリの危険、症状が出るまでの時間")
SRC_CORNELL_DHAKU = ("Cornell Riney Canine Health Center「Vomiting」", "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-topics/vomiting", "受診の目安、コーヒーかすのような吐物、吐き戻しとの違い")
SRC_CORNELL_GDV = ("Cornell Riney Canine Health Center「Gastric dilatation volvulus (GDV) or bloat」", "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-topics/gastric-dilatation-volvulus-gdv-or-bloat",
                   "胃がねじれる病気の症状と、なりやすい犬")
SRC_MERCK_VOMD = ("Merck Veterinary Manual（飼い主向け）「Vomiting in Dogs」（2024年9月更新）", "https://www.merckvetmanual.com/dog-owners/digestive-disorders-of-dogs/vomiting-in-dogs", "嘔吐と吐き戻しの違い、検査、くわしい検査が必要なとき")
SRC_IL_BVS = ("University of Illinois「Why Is My Pet Vomiting? Bilious Vomiting Syndrome」", "https://vetmed.illinois.edu/pet-health-columns/bilious-vomiting-syndrome-pet/", "早朝に黄色い液を吐く胆汁嘔吐症候群、寝る前の食事")
SRC_MERCK_FOOD = ("Merck Veterinary Manual「Food Hazards」", "https://www.merckvetmanual.com/special-pet-topics/poisoning/food-hazards", "チョコレート、ぶどう・レーズン、キシリトールなどの中毒")
SRC_MERCK_ALLIUM = ("Merck Veterinary Manual「Garlic and Onion (Allium spp) Toxicosis in Animals」", "https://www.merckvetmanual.com/toxicology/food-hazards/garlic-and-onion-allium-spp-toxicosis-in-animals", "玉ねぎ・ねぎの中毒で、おしっこに赤い色素が出ること")


def haku_sheet(who):
    """吐いたときの記録表（1回1行）。"""
    cols = ["日付", "時刻", "吐いたもの<br><small>色・形・量</small>", "食べてから<br><small>何時間</small>", "回数", "元気・食欲", "うんち", "気づいたこと"]
    note = "吐いた1回ごとに1行。続けて吐いたら、まとめて回数に。未消化、泡、黄色い液、血、写真を撮った、拾い食い、お薬、などは分かる範囲で。"
    if who == "neko":
        note = note.replace("未消化、", "毛玉、未消化、").replace("拾い食い、", "")
    top = '名前 <span>&nbsp;</span>　　<span style="min-width:70px">&nbsp;</span> 年 <span style="min-width:50px">&nbsp;</span> 月'
    return ("吐いたときの記録表（印刷用）", "吐いたときの記録表を印刷する（A4）", blank_sheet(cols, 26, top, note))


def neko_haku_about():
    return [
        '<h2 class="h2s first">すぐ病院へ連絡するとき</h2>',
        karte([("血が混じる・コーヒーかすのような茶色いものを吐く", "コーヒーかすのような黒っぽい粒は、消化された血のことがあります（Cornell大学の犬の資料）。"),
               ("何度もえずくのに、何も出ない", "毛玉や異物が詰まっていることがあります。ぜんそくなど、咳の病気のこともあります（Cornell大学）。"),
               ("1日に何度も吐く・ぐったりしている・食べない", "脱水が進みます。水を飲んでも吐くときは、待たずに連絡してください。"),
               ("おしっこが出ない・少ししか出ない", '吐く様子と一緒なら、<a href="/neko/bokoen/">尿道が詰まっている</a>おそれがあります。夜間でも連絡してください。'),
               ("ユリに触れた・食べたかもしれない", "花、葉、花粉、花びんの水まで、少しの量でも命に関わります。症状がなくても、すぐ連絡してください（International Cat Care）。"),
               ("ひも・リボン・おもちゃ・薬を飲みこんだかもしれない", "口やお尻からひもが見えても、引っぱらないでください。腸を傷つけることがあります。")]),
        '<p class="aside"><b>家で吐かせようとしないでください。</b>塩やオキシドールを飲ませる方法は危険です。何を、いつ、どのくらい食べたかを電話で伝えます。</p>',
        sec("元気はあるけれど、吐く"),
        '<p class="intro">健康な猫も、ときどき吐きます。ただ、Cornell大学は、<b>週に1回より多く吐く猫</b>は、早めに受診するようすすめています。元気があっても、毎日のように吐くのは「体質」と決めつけず、調べてもらってください。</p>',
        karte([("回数が少なくても受診するとき", "食欲が落ちた、やせてきた、水をたくさん飲む、おしっこが増えた・減った、下痢もある（Cornell大学）。"),
               ("子猫・シニアの猫・持病のある猫", "体力が落ちやすいので、1回でも早めに相談します。")]),
        sec("吐いたものの色と、考えられること"),
        karte([("黄色・黄緑の液", "胆汁という消化液が混じった色です。お腹が空いた時間が長いときに見られることがありますが、ほかの病気でも出ます。"),
               ("白い泡・透明な液", "胃に食べ物がないときに吐くと、こうなります。水を飲んだすぐあとのこともあります。"),
               ("茶色", "フードの色のことが多いですが、<b>コーヒーかすのような粒</b>や、便のようなにおいがあれば、すぐ連絡を。"),
               ("赤・ピンク", "口、食道、胃などの出血のおそれ。写真を撮って、その日のうちに受診します。"),
               ("未消化のフード", "食べてすぐなら、急いで食べた、食べすぎた、のほか、「吐き戻し」のことがあります（下で説明します）。")]),
        '<p class="aside">色だけで原因を見分けられるとした大学や学会の資料は、見つけられませんでした。色よりも、<b>回数、食べてからの時間、元気と食欲</b>が大切な手がかりです。吐いたものは、片づける前に写真を撮っておきます。</p>',
        sec("毛玉を吐く"),
        '<p class="intro">毛づくろいで飲みこんだ毛が、胃でかたまったものです。細長い筒の形で、長さは2〜3cmほどが多いとされています（Cornell大学）。</p>',
        karte([("どのくらいの頻度ならいい？", "Cornell大学は、1〜2週間に1回なら珍しくないとしています。一方、猫専門の獣医師の論文（2013年）は、<b>短毛の猫がよく吐くときは、隠れた病気のサイン</b>のことがあるとしています。増えてきたら、頻度にかかわらず相談してください。"),
               ("隠れていることがある病気", "ノミや皮膚のかゆみによるなめすぎ、痛みや不安、食事が合わないこと、腸の慢性の病気など（同じ論文）。"),
               ("長毛の猫", "よく毛玉を吐く猫は、短毛の約2倍多く見られました（同じ論文。1つの病院での聞き取り）。"),
               ("おうちでできること", "毎日ブラッシングをします（Cornell大学）。毛玉用のフードや、毛玉を流す薬は、自己判断で使わず、獣医さんに相談してください。"),
               ("危ない毛玉", "えずくのに出ない、1〜2日以上食べない、元気がない。腸に詰まると、手術が必要なことがあります（Cornell大学）。")]),
        sec("食べてすぐ吐く"),
        '<p class="intro">前ぶれもなく、力まずに、食べたままのフードが出てくるのは<b>「吐き戻し（吐出）」</b>で、嘔吐とは原因が違います（Merck Veterinary Manual）。くり返すときは、食道の病気も調べます。お腹を波打たせて吐く「嘔吐」と見分けるには、動画がいちばん役立ちます。</p>',
        karte([("急いで食べる猫では", "1回の量を減らして回数を分ける、早食いを防ぐ皿を使う、多頭飼いなら離れた場所で食べさせる、などを試します。"),
               ("フードを替えたばかりなら", "切り替えはゆっくり、日数をかけて行います。")]),
        sec("よくある原因"),
        karte([("食べ物・異物・中毒", "急いで食べた、植物、人の食べ物や薬、ひもなど。"),
               ("お腹の病気", '慢性の腸の炎症、<a href="/neko/benpi/">便秘</a>、膵炎、寄生虫、腫瘍など。'),
               ("お腹以外の病気", '<a href="/neko/jinzo/">腎臓病</a>、<a href="/neko/kojosen/">甲状腺機能亢進症</a>、<a href="/neko/tonyo/">糖尿病</a>、肝臓の病気など（Cornell大学）。シニアの猫で吐く回数が増えたら、血液検査と尿検査を相談してください。'),
               ("お薬", "飲み始めてから吐くようになったら、次に飲ませる前に連絡します。")]),
        sec("吐いたあとの、ごはんと水"),
        karte([("水は取り上げない", "点滴などで補わずに水を止めると、脱水が悪くなります（Merck Veterinary Manual）。少しずつ、何回かに分けて。"),
               ("ごはんは、落ち着いてから少しずつ", "いつもの量に戻すのは、吐かないのを確かめてからです。"),
               ("長く食べさせないのは避ける", "猫は、食べない状態が続くと、肝臓の病気を起こすことがあります（Cornell大学）。食事を抜くかどうかは、電話で獣医さんに聞いてください。"),
               ("人の吐き気止めは使わない", "猫に安全とは限りません。")]),
        sec("病院で受ける検査と治療"),
        karte([("はじめの検査", "お腹を触る診察、血液検査、便の検査。中毒、寄生虫、内臓の病気を調べます。"),
               ("X線・超音波", "異物、できもの、腸の様子を見ます。"),
               ("内視鏡など", "長く続くときに、腸の一部をとって調べることがあります。"),
               ("治療", "吐き気止め、点滴、消化のよい食事と、原因に合わせた治療をします（Cornell大学）。")]),
    ]


def inu_haku_about():
    return [
        '<h2 class="h2s first">すぐ病院へ連絡するとき</h2>',
        karte([("えずくのに、何も出ない・お腹がふくらんでいる", "胃がねじれる病気（胃拡張・胃捻転）のおそれがあります。よだれ、落ち着かない、ぐったりする、も特徴です。大型で胸の深い犬に多く、<b>一刻を争います</b>（Cornell大学）。"),
               ("血が混じる・コーヒーかすのようなものを吐く", "消化された血のことがあります（Cornell大学）。"),
               ("24時間より長く吐いている・元気がない・お腹を痛がる・熱がある", "Cornell大学が、連絡するようすすめている様子です。"),
               ("チョコレート、ぶどう・レーズン、キシリトール、玉ねぎ、薬、異物を食べたかもしれない", "症状が出る前でも、すぐ電話してください。"),
               ("子犬や、ワクチンが済んでいない犬", "パルボウイルスなどの重い感染症のことがあります。病院に入る前に、電話で伝えてください。")]),
        '<p class="aside"><b>家で吐かせようとしないでください。</b>塩やオキシドールを飲ませる方法は危険です。何を、いつ、どのくらい食べたかを電話で伝えます。</p>',
        sec("吐いたけれど、元気はある"),
        '<p class="intro">草を食べたあとなど、たまに1回吐いて、そのあとけろっとしているなら、その場かぎりのことが多いとされています。ただ、<b>週に1回でも、くり返し吐くなら、病気が隠れていることがあります</b>（Cornell大学）。1日に何度も吐くときは、元気があっても受診してください。</p>',
        sec("吐いたものの色と、考えられること"),
        karte([("黄色い液・黄色い泡", "胆汁という消化液の色です。朝早くだけ吐くなら、次の「胆汁嘔吐症候群」が考えられます。"),
               ("白い泡・透明な液", "胃に食べ物がないときや、水を飲んだすぐあとに見られます。えずくだけで何も出ないときは、胃がねじれる病気を疑い、すぐ連絡を。咳のあとに白い泡を出すこともあります。"),
               ("茶色", "フードの色のことが多いですが、<b>コーヒーかすのような粒</b>は血のことがあります。便のようなにおいがするときも、すぐ連絡してください。"),
               ("赤・ピンク", "出血のおそれ。写真を撮って、その日のうちに受診します。"),
               ("未消化のフード", "食べてすぐか、何時間もたってからかで、考える病気が変わります。")]),
        '<p class="aside">色だけで原因を見分けられるとした大学や学会の資料は、見つけられませんでした。<b>回数、食べてからの時間、元気と食欲</b>のほうが大切な手がかりです。吐いたものは、片づける前に写真を撮っておきます。</p>',
        sec("朝、黄色い液を吐く（空腹のとき）"),
        '<p class="intro">朝早くに黄色い液を吐き、それ以外は元気な犬では、<b>胆汁嘔吐症候群</b>が考えられます。胃が空のあいだに、腸から胆汁が逆流して、胃を荒らすためとされています（Illinois大学）。</p>',
        karte([("寝る前に、少しだけ食べさせる", "1日の食事の一部を、寝る直前に回します。これでよくなる犬が多いとされています。全体の量は増やしません。"),
               ("それでも続くとき", "フードを替える、胃の薬を使う、などの方法があります。"),
               ("ほかの病気がないことが前提です", "寄生虫、異物、慢性の膵炎、腫瘍でも、ときどき吐きます。食欲が落ちた、やせてきた、朝以外にも吐く、なら検査を受けてください（Illinois大学）。")]),
        sec("フードが未消化のまま出てくる"),
        karte([("食べてすぐ、力まずに出てくる", "「吐き戻し（吐出）」のことがあります。えずく前ぶれがなく、筒のような形で出ることもあります（Merck Veterinary Manual）。食道の病気で起こるので、くり返すときは受診を。"),
               ("お腹を波打たせて吐く", "「嘔吐」です。早食い、食べすぎ、食後すぐの運動のほか、胃腸の病気でも起こります。"),
               ("何時間もたってから、未消化で吐く", "胃から先へ進みにくくなっていることがあります。くり返すなら、早めに相談してください。"),
               ("早食いの犬では", "1回の量を減らして回数を分ける、早食いを防ぐ皿を使う。")]),
        '<p class="aside">食べたものをまた食べようとしたら、止めて片づけます。吐いた量と中身も、先に見ておきます。</p>',
        sec("よくある原因"),
        karte([("食べたもの", "拾い食い、脂の多いもの、フードの急な切り替え、異物。"),
               ("お腹の病気", '<a href="/inu/suien/">膵炎</a>、胃腸炎、腸の詰まり、寄生虫など。<a href="/inu/geri/">下痢・血便</a>もあるときは、脱水が早く進みます。'),
               ("お腹以外の病気", '<a href="/inu/jinzo/">腎臓病</a>、肝臓の病気、<a href="/inu/addison/">アジソン病</a>、<a href="/inu/tonyo/">糖尿病</a>の悪化など。'),
               ("乗り物酔い・お薬", "決まった場面で吐くなら、病院で相談できます。")]),
        sec("吐いたあとの、ごはんと水"),
        karte([("水は取り上げない", "点滴などで補わずに水を止めると、脱水が悪くなります（Merck Veterinary Manual）。少しずつ、何回かに分けて。"),
               ("食事を抜くかどうか", "1回だけ吐いた犬では、食事を12時間ほど休む方法が紹介されています（Cornell大学）。ただ、子犬、小型犬、糖尿病など持病のある犬では危険なことがあります。<b>電話で確認してから</b>にしてください。"),
               ("再開するとき", "消化のよいものを少しずつ。Cornell大学は、白いごはんとゆでた鶏肉を2日ほど、としています。長くは続けません。"),
               ("人の吐き気止めや胃薬は使わない", "犬に安全とは限りません。")]),
        sec("病院で受ける検査と治療"),
        karte([("はじめの検査", "お腹と口の中の診察、X線。異物など、命に関わるものを先に調べます（Merck Veterinary Manual）。"),
               ("血液・尿・便の検査", "内臓の病気、感染症、寄生虫を調べます。"),
               ("超音波・内視鏡", "長く続く、血が混じる、やせてきた、などのときに行います。"),
               ("治療", "吐き気止め、点滴、食事の見直しと、原因に合わせた治療をします。")]),
    ]


def neko_jinzo_about():
    return [
        sec("どんな病気か"),
        '<p class="intro">腎臓は、血液をろ過しておしっこを作り、血圧の調整も助けています。<b>慢性腎臓病</b>は、この働きが時間をかけて失われていく状態です。</p>',
        karte([("高齢の猫に多い病気です", "Cornell大学は、10歳を超える猫の最大40％、15歳を超える猫の80％がかかるとしています。分かっている危険因子は年齢だけ、とも説明しています。"),
               ("進んでいく病気です", "根本的に治す方法はなく、治療は「進行を遅らせること」と「生活の質を保つこと」が目的になります（Cornell大学・IRIS）。")]),
        sec("よくある症状", "Cornell大学の資料に挙げられているものです。"),
        karte([("はじめのうち", "はっきりした症状が出ないことが、とても多いとされています。"),
               ("おしっこと水", "おしっこの量が増え、それを補うように水をたくさん飲むようになります。"),
               ("食欲と体重", "食欲が落ちる、元気がない、毛づくろいをしなくなる、体重が減る。"),
               ("血圧が高くなったとき", "急に目が見えにくくなる、ふらつく、ぼんやりする。"),
               ("貧血があるとき", "元気や食欲がなく、歯ぐきが白っぽい。")]),
        '<p class="aside"><b>これらは、ほかの病気でも起こります。</b>症状だけでは腎臓病かどうか分かりません。気になる変化があれば、いつから・どのくらいかをメモして、病院で検査を受けてください。</p>',
        sec("病院で受ける検査"),
        karte([("血液検査", "BUN（尿素窒素）・クレアチニン・SDMAの3つの老廃物と、リン・カリウムなどの電解質、赤血球の数。"),
               ("尿検査", "おしっこの濃さ（尿比重）、たんぱく（UPC）、細菌の有無など。"),
               ("血圧", "腎臓病の猫では高くなることがあるため、診察の大切な一部とされています。"),
               ("画像の検査", "おなかの超音波やX線で、腎臓の形や、ほかの原因がないかを見ます。")]),
        '<p class="aside">Cornell大学は、状態が落ち着いて水分が足りているときに、2週間以内に2回の血液と尿の検査をして判断するのが理想、としています。数値の読み方は <a href="/neko/jinzo/kensachi/">腎臓の検査値 早見表</a> にまとめました。</p>',
        sec("ステージ（IRISの区分）", "慢性腎臓病と診断されたあと、治療と経過観察のために分ける区分です。"),
        table(["ステージ", "クレアチニン<br><small>mg/dL</small>", "SDMA<br><small>μg/dL</small>"],
              [("1", "1.6未満", "18未満"), ("2", "1.6〜2.8", "18〜25"), ("3", "2.9〜5.0", "26〜38"), ("4", "5.0を超える", "38を超える")]),
        table(["ステージ", "IRISの説明"],
              [("1", "クレアチニンは基準範囲内。尿が薄い、腎臓の形の異常、尿たんぱくなど、ほかの異常がある"),
               ("2", "症状はないか、あっても軽いことが多い"),
               ("3", "全身の症状が出ることがある。出方や強さには幅がある"),
               ("4", "全身の症状が出る危険が高くなる")], " stg"),
        '<p class="aside"><b>この表は、診断のための表ではありません。</b>IRISは、クレアチニンやSDMAが高いというだけでは慢性腎臓病の診断にならない、としています。ステージは、尿たんぱく（UPC）と血圧の区分とあわせて決まります。</p>',
        sec("治療の流れ", "IRISが猫のステージごとに挙げている内容です。その子に合わせて決めるもの、とされています。"),
        table(["ステージ", "主にすること"],
              [("1", "腎臓に負担のかかる薬の見直し。腎盂腎炎や尿管の詰まりなど、治せる原因がないかの確認。血圧と尿たんぱくの測定。新鮮な水をいつでも飲めるようにする。血圧や尿たんぱくが高ければ、その治療"),
               ("2", "上に加えて、腎臓用の療法食を検討。リンを抑える（まず食事、足りなければリン吸着剤）。カリウムが低ければ補う。吐き気や食欲の低下、貧血があればその治療"),
               ("3", "上に加えて、腎臓用の療法食を与える。必要に応じて、水分を保つための輸液を続ける。血液が酸性に傾いていれば補正。薬で食欲が戻らないときは、栄養チューブを検討"),
               ("4", "上に加えて、栄養と水分が不足しないための取り組みを強める。透析や腎移植の検討。生活の質を保つ治療の比重が大きくなる")], " stg"),
        '<p class="aside">お薬の名前と量、輸液の量は、このページには載せていません。その子の状態で変わるため、かかりつけの獣医さんの指示に従ってください。IRISは、血圧の治療中は、落ち着いたあとも少なくとも3か月ごとに確認するとしています。</p>',
    ]


def inu_shinzo_about():
    return [
        sec("どんな病気か"),
        '<p class="intro">心臓の左側にある<b>僧帽弁</b>が、年齢とともに厚くなって閉じにくくなり、血液が逆流する病気です。逆流が続くと心臓が大きくなり、心不全に進むことがあります（Tufts大学）。粘液腫様僧帽弁疾患（MMVD）、僧帽弁閉鎖不全症とも呼ばれます。</p>',
        karte([("犬でいちばん多い心臓病です", "ACVIMの指針は、北米の動物病院で診る犬の心臓病の約75％を占めるとしています。"),
               ("小型犬・高齢の犬に多い", "体重20kg未満の犬に多く、オスはメスの約1.5倍。小型犬種では、13歳までに最大85％に弁の変化が見られるとされています。"),
               ("かかりやすい犬種", "キャバリア・キング・チャールズ・スパニエル、ダックスフンド、ミニチュア・プードル、トイ・プードルが挙げられています。キャバリアは若いうちから起こりやすいとされています。")]),
        sec("よくある症状"),
        karte([("はじめのうち", "症状はなく、診察の聴診で心雑音が見つかって分かることが多い病気です。ゆっくり進みます（Tufts大学）。"),
               ("心不全になったとき", "咳、息が苦しそう、失神。Tufts大学は、ひどい咳・呼吸が苦しい・失神は、急いで受診が必要な場合があるとしています。")]),
        '<p class="aside"><b>咳や呼吸の変化は、ほかの病気でも起こります。</b>症状だけでは心臓病かどうか分かりません。動画を撮っておくと、診察でそのまま見せられます。</p>',
        sec("病院で受ける検査", "Tufts大学の資料に挙げられているものです。"),
        karte([("聴診", "心雑音、リズムの乱れ、呼吸の回数と様子、肺の音。"),
               ("胸のX線", "心臓の大きさと、肺の状態を見ます。"),
               ("心エコー（超音波）", "弁の動きと逆流、心臓の各部屋の大きさを見ます。ACVIMは、治療を始める段階かどうかを見分けるのにいちばん確かな方法としています。"),
               ("血圧・心電図・血液と尿の検査", "ACVIMは、心雑音のある犬すべてに血圧の測定をすすめています。血液検査のNT-proBNPが、重さの判断の助けになることがあります。")]),
        sec("ステージ（ACVIMの区分）"),
        table(["ステージ", "どんな状態か"],
              [("A", "かかりやすい犬種だが、いまは心臓に変化が見つからない"),
               ("B1", "心雑音はあるが症状はなく、心臓の拡大がない（または基準に届かない）"),
               ("B2", "症状はないが、逆流が続いて心臓が基準を超えて大きくなっている"),
               ("C", "心不全の症状が、いまある、または過去にあった"),
               ("D", "標準的な治療では、心不全の症状を抑えにくい")], " stg"),
        '<p class="aside">B2の基準としてACVIMが挙げているのは、心雑音の強さが6段階の3以上、心エコーの左心房と大動脈の比（LA/Ao）が1.6以上、左心室の大きさ（LVIDDN）が1.7以上、X線での心臓の大きさ（VHS）が10.5を超える、の4つです。どの段階かは、検査をもとに獣医さんが判断します。</p>',
        sec("治療の流れ"),
        table(["ステージ", "主にすること"],
              [("A", "薬も食事療法もすすめない。小型犬やかかりやすい犬種は、年に1回の聴診（ACVIM）"),
               ("B1", "薬も食事療法もすすめない。6〜12か月後に、心エコーまたはX線で再検査（ACVIM）"),
               ("B2", "症状が出る前から治療を始めることをすすめる（ACVIM）。心臓の拡大が中くらいのとき、ピモベンダンという薬をすすめることがある（Tufts大学）"),
               ("C・D", "利尿薬、ピモベンダン、ACE阻害薬などを組み合わせ、進み方に応じて薬を足していく。進んだ段階では、塩分を控えた食事と運動の加減。手術は、できる施設が世界でも限られる（Tufts大学）")], " stg"),
        '<p class="aside">お薬の量は、このページには載せていません。Tufts大学は、利尿薬などを続けるあいだ、腎臓の数値と電解質を見る血液検査を2〜6か月ごとに行うことが多いとしています。</p>',
        sec("おうちでは、寝ているときの呼吸数を"),
        '<p class="intro">Tufts大学は、落ち着いているとき（できれば休んでいるときや寝ているとき）に、1分間の呼吸の回数を数えることをすすめています。30秒数えて2倍にしてもかまいません。ハアハアしているときは数えません。</p>',
        '<p class="aside">同じ資料では、健康な犬や猫はふつう1分間に32〜35回より少なく、心不全がよく抑えられている子の多くは35回未満、35回を超えるときや苦しそうなときは獣医さんに連絡を、とされています。<b>連絡する目安の回数は、かかりつけの獣医さんに確認してください。</b></p>',
    ]


def build_disease_hubs():
    no_judge = ("数値が良いか悪いかを教えてくれますか？", "いいえ。このサイトとアプリは記録のための道具で、数値の良し悪しや治療の判断はしません。記録を見せて、かかりつけの先生に確認してください。")
    free = ("無料で使えますか？", "記録表とカウンターは無料で、登録なしで使えます。アプリも毎日の記録は無料・広告なしです。")

    # 猫の腎臓病
    disease_hub("/neko/jinzo/", [("猫", "/neko/"), ("腎臓病", "/neko/jinzo/")], "jinzo",
        "猫の腎臓病（慢性腎臓病）｜症状・検査・ステージ・治療の流れと、おうちの記録",
        "猫の慢性腎臓病について、よくある症状、病院で受ける検査、IRISのステージ1〜4、ステージごとの治療の流れを、大学と国際的な研究グループの資料からまとめました。おうちでつける記録と、印刷できる記録表つき。",
        "猫の腎臓病（慢性腎臓病）", "症状・検査・ステージ・治療の流れと、おうちの記録",
        "猫の慢性腎臓病（CKD）について、<b>症状・検査・ステージ・治療の流れ</b>を、Cornell大学とIRIS（国際獣医腎臓病研究グループ）の資料からまとめました。<br>後半に、診察で伝えやすい記録のしかたと、記録表・アプリを載せています。",
        [("体重", "同じ体重計・同じ時間帯で量ると、変化が見やすくなります。"),
         ("ごはんと水", "食べた量は「いつもの何割くらい」でも十分です。水は、気づいた変化をメモしておきます。"),
         ("おしっことうんち", "回数や量がいつもと違うと感じた日に、ひとこと残します。"),
         ("吐いた回数", "いつ・何を吐いたかを、日付と一緒に。"),
         ("お薬と皮下点滴", "飲ませた・飲めなかった、点滴の量と刺した場所。先生の指示どおりにできたかが分かります。"),
         ("血液検査の数値と、検査票そのもの", "検査票は写真で残しておくと、別の病院でもそのまま見せられます。")],
        [("皮下点滴の記録表", "/neko/jinzo/hika-tenteki-kirokuhyo/", "日付・量・刺した場所を1か月分。印刷できます", None),
         ("皮下点滴の困りごとQ&amp;A", "/neko/jinzo/hika-tenteki-qa/", "一人でする・針の向き・ふくらみ・入れすぎたとき", None),
         ("腎臓の検査値 早見表", "/neko/jinzo/kensachi/", "クレアチニン・BUN・SDMAの範囲とステージ。印刷できる記録表つき", None),
         ("ごはんの記録表", "/neko/jinzo/gohan-kirokuhyo/", "療法食への切り替えの進め方と、食べた割合を1か月分", None),
         ("おしっこの回数と記録表", "/neko/oshikko/", "1日何回？目安と、1か月分のトイレの記録表", None),
         ("飲水量の測り方と計算", "/neko/insuiryo/", "1日に飲んだ水を測って、体重1kgあたりの量を出します", None),
         ("薬の飲ませ方と投薬チェック表", "/neko/kusuri/", "おやつで包む・直接飲ませる手順と、印刷できるチェック表", None)],
        '毎日の記録をワンタップでつけて、検査の数値をグラフにし、先生に見せるPDFにまとめるアプリが <a href="/nyanjin/">にゃん腎ノート</a> です。記録は無料・広告なし。',
        [("毎日ぜんぶ記録しないといけませんか？", "いいえ。続けられる項目だけで大丈夫です。どれを優先するかは、かかりつけの獣医さんに聞いてみてください。"),
         ("皮下点滴の量や回数は、どう決めればいいですか？", "量・回数・刺す場所は、かかりつけの獣医さんの指示に従ってください。このページの記録表は、指示どおりにできたかを残すためのものです。"),
         ("猫の腎臓病は治りますか？", "Cornell大学は、慢性腎臓病は進んでいく病気で、根本的に治す方法はないとしています。IRISは、治療を「進行を遅らせるもの」と「生活の質を保つもの」の2つに分けて示しています。"),
         ("療法食は、いつから始めますか？", "IRISの資料では、ステージ2で検討し、ステージ3からは与えるとされています。食欲が落ちる前のほうが切り替えやすい、とも書かれています。始める時期と切り替え方は、かかりつけの獣医さんと決めてください。"),
         ("ステージが分かれば、あとどのくらいか分かりますか？", "このページでは扱いません。進み方はその子によって大きく違います。"),
         no_judge, free],
        about=neko_jinzo_about(),
        sources=[SRC_CORNELL_CKD2, SRC_IRIS_STAGE26, SRC_IRIS_CAT_TX, SRC_IRIS_POCKET])

    # 猫の糖尿病
    disease_hub("/neko/tonyo/", [("猫", "/neko/"), ("糖尿病", "/neko/tonyo/")], "tonyo",
        "猫の糖尿病｜症状・検査・治療の流れ・寛解と、おうちの記録",
        "猫の糖尿病について、よくある症状、病院で受ける検査、インスリン・食事・飲み薬による治療の流れ、寛解、低血糖のサインを、大学と学会の資料からまとめました。おうちでつける記録と、印刷できるインスリン注射の記録表つき。",
        "猫の糖尿病", "症状・検査・治療の流れ・寛解と、おうちの記録",
        "猫の糖尿病について、<b>症状・検査・治療の流れ・寛解</b>を、Cornell大学やAAHA（米国動物病院協会）の指針などからまとめました。<br>後半に、毎日の注射と血糖値を診察で見せやすい形で残すための記録表・アプリを載せています。",
        [("インスリンを打った時刻と単位", "朝と夕、それぞれ「何時に・何単位」。打てなかった日も、そのまま書いておきます。"),
         ("食べた量", "注射の前後でどのくらい食べたか。「いつもの何割」で十分です。"),
         ("血糖値は、時刻とセットで", "同じ数値でも、測った時刻で意味が変わります。数値だけでなく時刻も残します。"),
         ("体重", "週に1回でも、続けて残すと変化が見えます。"),
         ("いつもと違った様子", "ふらつく、元気がないなど、気づいたことを日付と一緒に。あわてる前に、どうなったら連絡するかを先生に聞いておくと安心です。")],
        [("インスリン注射の記録表", "/neko/tonyo/insulin-kirokuhyo/", "朝夕の時刻・単位・場所・食べた量を1か月分。印刷できます", None),
         ("飲水量の測り方と計算", "/neko/insuiryo/", "1日に飲んだ水を測って、体重1kgあたりの量を出します", None),
         ("体型の早見表（BCS）", "/neko/bcs/", "肋骨・くびれ・お腹の線で、体型を9段階で見ます", None)],
        '朝夕のインスリンと血糖値をワンタップで記録し、1日の血糖の流れをグラフにして、先生に見せるPDFにまとめるアプリが <a href="/nyanto/">にゃん糖ノート</a> です。記録は無料・広告なし。',
        [("インスリンの量は、血糖値を見て自分で変えていいですか？", "量の変更は、かならずかかりつけの獣医さんの指示に従ってください。このサイトとアプリは、量の判断をしません。"),
         ("血糖値は毎日測らないといけませんか？", "測る頻度は、かかりつけの獣医さんと決めてください。測った日は、時刻と一緒に残しておくと診察で役立ちます。"),
         ("猫の糖尿病は治りますか？", "インスリンや薬なしで血糖を保てる「寛解」になる猫がいます。AAHAの2026年の指針は、米国での平均としておよそ30％という数字を挙げ、寛解しても治ったわけではなく再発はよくある、としています。"),
         ("注射ではなく、飲み薬だけで治療できますか？", "1日1回の飲み薬（SGLT2阻害薬）がありますが、新しく診断され、ほかは健康で、インスリンを使ったことのない猫が対象とされ、すべての猫に合うわけではありません。使えるかどうかは、かかりつけの獣医さんが判断します。"),
         ("あとどのくらい生きられますか？", "このページでは扱いません。経過はその子によって大きく違います。"),
         no_judge, free],
        about=neko_tonyo_about(),
        sources=[SRC_CORNELL_DM2, SRC_ICC_DM2, SRC_AAHA_CAT26, SRC_ISFM_DM, SRC_MERCK_DM])

    # 猫の甲状腺
    disease_hub("/neko/kojosen/", [("猫", "/neko/"), ("甲状腺機能亢進症", "/neko/kojosen/")], "kojosen",
        "猫の甲状腺機能亢進症｜症状・検査・4つの治療と、おうちの記録",
        "猫の甲状腺機能亢進症について、よくある症状、病院で受ける検査、4つの治療（薬・放射性ヨウ素・手術・療法食）の特徴、腎臓との関係を、大学と学会の資料からまとめました。お薬・体重・検査の数値の記録のしかたつき。",
        "猫の甲状腺機能亢進症", "症状・検査・4つの治療と、おうちの記録",
        "猫の甲状腺機能亢進症について、<b>症状・検査・4つの治療</b>を、Cornell大学やAAFP（全米猫獣医師協会）の指針などからまとめました。<br>後半に、毎日のお薬と体重、検査の数値を診察で見せやすい形で残すための記録のしかたとアプリを載せています。",
        [("お薬を飲ませた時刻と量", "朝と晩、飲めた・飲めなかった・吐き出した、をそのまま残します。"),
         ("体重", "同じ体重計・同じ時間帯で。増えた・減ったの流れが見えるように続けます。"),
         ("食欲と、よく鳴く・落ち着かないなどの様子", "気づいた日に、ひとことだけ。"),
         ("T4と腎臓の検査の数値", "甲状腺と腎臓の数値は一緒に見ることが多いとされています。検査のたびに両方を並べて残します。")],
        [("薬の飲ませ方と投薬チェック表", "/neko/kusuri/", "おやつで包む・直接飲ませる手順と、印刷できるチェック表", None),
         ("体型の早見表（BCS）", "/neko/bcs/", "肋骨・くびれ・お腹の線で、体型を9段階で見ます", None),
         ("飲水量の測り方と計算", "/neko/insuiryo/", "1日に飲んだ水を測って、体重1kgあたりの量を出します", None)],
        '甲状腺のお薬と体重を毎日記録し、T4と腎臓の検査の数値を並べて経過を見られる専用アプリが <a href="/nyanko/">にゃん甲ノート</a> です。記録は無料・広告なし。',
        [("お薬の量は、様子を見て変えていいですか？", "量の変更は、かならずかかりつけの獣医さんの指示に従ってください。このサイトとアプリは、量の判断をしません。"),
         ("腎臓病のアプリと、どちらを使えばいいですか？", "甲状腺のお薬と検査を中心に残したい方は、にゃん甲ノートが向いています。皮下点滴の記録が中心なら、にゃん腎ノートをご覧ください。"),
         ("猫の甲状腺機能亢進症は治りますか？", "治療の方法によります。Cornell大学は、放射性ヨウ素ではおよそ95％の猫が治り、手術でも多くは長く治った状態になる、としています。薬と療法食は、治すのではなく抑える治療で、続ける必要があります。"),
         ("薬を飲んでくれません。", "皮膚に塗るタイプの薬もあります（Cornell大学）。変えられるかどうかは、かかりつけの獣医さんに相談してください。飲ませ方は「猫の薬の飲ませ方」のページにまとめています。"),
         ("あとどのくらい生きられますか？", "このページでは扱いません。経過はその子によって大きく違います。"),
         no_judge, free],
        about=neko_kojosen_about(),
        sources=[SRC_CORNELL_HT, SRC_ICC_HT, SRC_AAFP_HT, SRC_MERCK_HT])

    # 犬の心臓病
    disease_hub("/inu/shinzo/", [("犬", "/inu/"), ("心臓病", "/inu/shinzo/")], "shinzo",
        "犬の心臓病（僧帽弁閉鎖不全症）｜症状・検査・ステージ・治療の流れと、おうちの記録",
        "犬でいちばん多い心臓病、僧帽弁閉鎖不全症について、症状、病院で受ける検査、ACVIMのステージA〜D、ステージごとの治療の流れを、学会と大学の資料からまとめました。寝ているときの呼吸数の数え方と記録表つき。",
        "犬の心臓病（僧帽弁閉鎖不全症）", "症状・検査・ステージ・治療の流れと、おうちの記録",
        "犬でいちばん多い心臓病、<b>僧帽弁閉鎖不全症</b>について、<b>症状・検査・ステージ・治療の流れ</b>を、ACVIM（米国獣医内科学会）の指針とTufts大学の資料からまとめました。<br>後半に、おうちで数える呼吸数と、お薬・咳の記録のしかたを載せています。",
        [("寝ているときの呼吸数", "ぐっすり寝ているときに数えます。毎日同じ条件で残すと、変化に気づきやすくなります。"),
         ("お薬", "朝と晩、飲めた・飲めなかった。飲ませ方の工夫も一緒にメモしておくと、家族で引き継げます。"),
         ("咳", "いつ・どのくらい続いたか。動画を撮っておくと、診察で見せられます。"),
         ("体重と食欲", "週に1回でも、続けて残すと流れが見えます。")],
        [("犬の呼吸数カウンター", "/inu/kokyusu/", "寝ているときの呼吸を30秒タップして数えます", None),
         ("呼吸数の記録表（犬）", "/inu/kokyusu/kirokuhyo/", "寝ているときの呼吸数を1か月分。印刷できます", None),
         ("咳の記録表", "/inu/shinzo/seki-kirokuhyo/", "咳の原因と、時間帯・きっかけを1か月分。印刷できます", None),
         ("犬の心拍数カウンター", "/inu/shinpakusu/", "15秒タップして、1分あたりの回数を出します", None),
         ("体型の早見表（BCS）", "/inu/bcs/", "肋骨・くびれ・お腹の線で、体型を9段階で見ます", None)],
        '暗い画面の夜用モードで呼吸数を数えてそのまま記録し、お薬・咳・体重とあわせて先生に見せるPDFにまとめるアプリが <a href="/wanshin/">わん心ノート</a> です。記録は無料・広告なし。',
        [("呼吸数は、1分間ずっと数えないといけませんか？", "このサイトのカウンターは30秒数えて2倍し、1分あたりの回数を出します。数え方は、かかりつけの獣医さんに教わった方法を優先してください。"),
         ("何回なら大丈夫ですか？", "目安はその子によって違います。かかりつけの獣医さんに「何回を超えたら連絡するか」を確認しておくと安心です。このサイトとアプリは、回数の良し悪しを判断しません。"),
         ("心雑音があると言われました。すぐに薬が必要ですか？", "ACVIMの指針では、心臓の拡大がない段階（ステージB1）では薬も食事療法もすすめておらず、6〜12か月後の再検査をすすめています。どの段階にあたるかは、心エコーやX線の検査で獣医さんが判断します。"),
         ("僧帽弁閉鎖不全症は、かならず心不全になりますか？", "Tufts大学は、この病気の犬がみな心不全になるわけではない、としています。ゆっくり進む病気で、症状が出る前に見つかることも多いと説明しています。"),
         ("ステージが分かれば、あとどのくらいか分かりますか？", "このページでは扱いません。進み方はその子によって大きく違います。"),
         free],
        about=inu_shinzo_about(),
        sources=[SRC_ACVIM_MMVD, SRC_TUFTS_DOG, SRC_TUFTS])

    # 犬の腎臓病（アプリは未提供。記録表で需要を測る）
    disease_hub("/inu/jinzo/", [("犬", "/inu/"), ("腎臓病", "/inu/jinzo/")], "jinzo",
        "犬の腎臓病（慢性腎臓病）｜症状・検査・ステージ・治療の流れと、おうちの記録",
        "犬の慢性腎臓病について、症状、病院で受ける検査、IRISのステージ1〜4（クレアチニン・SDMA）、ステージごとの治療の流れを、国際的な研究グループなどの資料からまとめました。食事のページと、印刷できる記録表つき。",
        "犬の腎臓病（慢性腎臓病）", "症状・検査・ステージ・治療の流れと、おうちの記録",
        "犬の慢性腎臓病について、<b>症状・検査・ステージ・治療の流れ</b>を、IRIS（国際獣医腎臓病研究グループ）の2026年の資料などからまとめました。<br>後半に、診察で伝えやすい記録のしかたと、記録表を載せています。",
        [("体重", "同じ体重計・同じ時間帯で量ると、変化が見やすくなります。"),
         ("ごはんと水", "食べた量は「いつもの何割くらい」でも十分です。食べたもの・食べなかったものも、気づいたら残します。"),
         ("おしっことうんち", "回数や量がいつもと違うと感じた日に、ひとこと残します。"),
         ("吐いた回数", "いつ・何を吐いたかを、日付と一緒に。"),
         ("お薬と皮下点滴", "飲ませた・飲めなかった、点滴の量と刺した場所。先生の指示どおりにできたかが分かります。"),
         ("血液検査の数値と、検査票そのもの", "検査票は写真で残しておくと、別の病院でもそのまま見せられます。")],
        [("皮下点滴の記録表（犬）", "/inu/jinzo/hika-tenteki-kirokuhyo/", "日付・量・刺した場所を1か月分。印刷できます", None),
         ("犬の腎臓病の食事と記録表", "/inu/jinzo/gohan-kirokuhyo/", "療法食・おやつ・食べてはいけないものと、1か月分の記録表", None),
         ("飲水量の測り方と計算（犬）", "/inu/insuiryo/", "1日に飲んだ水を測って、体重1kgあたりの量を出します", None)],
        '犬の腎臓病のための専用アプリは、いま準備を検討しています。それまでは、上の記録表を印刷してお使いください。猫の腎臓病には <a href="/nyanjin/">にゃん腎ノート</a> があります。',
        [("皮下点滴の量や回数、刺す場所は、どう決めればいいですか？", "量・回数・刺す場所は、かかりつけの獣医さんの指示に従ってください。このページの記録表は、指示どおりにできたかを残すためのものです。"),
         ("食べていいもの・いけないものを教えてくれますか？", "大学などの資料にあるおやつの例と、食べてはいけないものを「犬の腎臓病の食事と記録表」のページにまとめています。その子に合うかどうかは、かかりつけの獣医さんに確認してください。"),
         ("犬の腎臓病は治りますか？", "慢性腎臓病は進んでいく病気で、失われた働きは元に戻らないとされています（Merck Veterinary Manual）。急に起こった腎臓の障害は、回復することがあります。どちらなのかを先生に確認してください。"),
         ("あとどのくらい生きられますか？", "このページでは扱いません。経過はその子によって大きく違います。"),
         no_judge, free],
        about=inu_jinzo_about(),
        sources=[SRC_IRIS_DOG_TX, SRC_IRIS_POCKET_DOG, SRC_IRIS_RISK, SRC_MERCK_CKD_DOG, SRC_MERCK_RENAL])

    # 犬の糖尿病（アプリは未提供）
    disease_hub("/inu/tonyo/", [("犬", "/inu/"), ("糖尿病", "/inu/tonyo/")], "tonyo",
        "犬の糖尿病｜症状・検査・治療の流れ・白内障と、おうちの記録",
        "犬の糖尿病について、症状、病院で受ける検査、インスリン・食事・運動による治療の流れ、低血糖のサイン、多くの犬に起こる白内障を、大学と学会の資料からまとめました。印刷できるインスリン注射の記録表つき。",
        "犬の糖尿病", "症状・検査・治療の流れ・白内障と、おうちの記録",
        "犬の糖尿病について、<b>症状・検査・治療の流れ・白内障</b>を、Cornell大学やAAHA（米国動物病院協会）の2026年の指針などからまとめました。<br>後半に、毎日の注射と血糖値を診察で見せやすい形で残すための記録表を載せています。",
        [("インスリンを打った時刻と単位", "朝と夕、それぞれ「何時に・何単位」。打てなかった日も、そのまま書いておきます。"),
         ("注射した場所", "毎回どこに打ったかを残しておくと、同じ場所が続いていないかを自分で確かめられます。打つ場所は獣医さんに教わってください。"),
         ("食べた量", "注射の前後でどのくらい食べたか。「いつもの何割」で十分です。"),
         ("血糖値は、時刻とセットで", "同じ数値でも、測った時刻で意味が変わります。数値だけでなく時刻も残します。"),
         ("水を飲む量・おしっこ・体重", "いつもと違うと感じた日に、ひとこと残します。")],
        [("インスリン注射の記録表（犬）", "/inu/tonyo/insulin-kirokuhyo/", "朝夕の時刻・単位・場所・食べた量を1か月分。印刷できます", None),
         ("飲水量の測り方と計算（犬）", "/inu/insuiryo/", "1日に飲んだ水を測って、体重1kgあたりの量を出します", None)],
        '犬の糖尿病のための専用アプリは、いま準備を検討しています。それまでは、上の記録表を印刷してお使いください。猫の糖尿病には <a href="/nyanto/">にゃん糖ノート</a> があります。',
        [("インスリンの量は、血糖値を見て自分で変えていいですか？", "量の変更は、かならずかかりつけの獣医さんの指示に従ってください。このサイトは、量の判断をしません。"),
         ("注射はどこに打てばいいですか？", "打つ場所と打ち方は、かかりつけの獣医さんに教わってください。このページの記録表は、打った場所を残して順番を確かめるためのものです。"),
         ("犬の糖尿病は治りますか？", "犬では、インスリンの注射を生涯続けることが多いとされています（Cornell大学）。インスリンが要らなくなることは、まれとされています（AAHA）。避妊していないメスで発情のあとに起こった場合は、早い避妊手術でよくなることがあります（AAHA）。"),
         ("ごはんを食べないとき、インスリンは打ちますか？", "資料によって書き方が違います。自己判断せず、食べないときにどうするかを、前もってかかりつけの獣医さんと決めておいてください。"),
         ("あとどのくらい生きられますか？", "このページでは扱いません。経過はその子によって大きく違います。"),
         no_judge, free],
        about=inu_tonyo_about(),
        sources=[SRC_CORNELL_DOGDM, SRC_CORNELL_DOGDM2, SRC_CORNELL_CATARACT, SRC_AAHA_DOG26, SRC_AAHA, SRC_MERCK_DOGDM, SRC_WSU_DM])

    # 猫の心臓病（アプリは未提供）
    disease_hub("/neko/shinzo/", [("猫", "/neko/"), ("心臓病", "/neko/shinzo/")], "shinzo",
        "猫の心臓病（肥大型心筋症）｜症状・検査・ステージ・治療の流れと、おうちの記録",
        "猫でいちばん多い心臓病、肥大型心筋症について、気づきにくい症状、病院で受ける検査、ACVIMのステージA〜D、治療の流れ、血栓のサインを、学会と大学の資料からまとめました。寝ているときの呼吸数の数え方と記録表つき。",
        "猫の心臓病（肥大型心筋症）", "症状・検査・ステージ・治療の流れと、おうちの記録",
        "猫でいちばん多い心臓病、<b>肥大型心筋症</b>について、<b>症状・検査・ステージ・治療の流れ</b>を、ACVIM（米国獣医内科学会）の指針や大学の資料からまとめました。<br>後半に、おうちで数える呼吸数と、記録のしかたを載せています。",
        [("寝ているときの呼吸数", "ぐっすり寝ているときに数えます。毎日同じ条件で残すと、変化に気づきやすくなります。"),
         ("お薬", "飲めた・飲めなかった・吐き出した、をそのまま残します。"),
         ("食欲と体重", "食べた量は「いつもの何割」で十分です。体重は週に1回でも。"),
         ("いつもと違う様子", "隠れている、遊ばない、高い所に上がらないなど、気づいた日にひとこと。呼吸が気になるときは、動画を撮っておくと診察で見せられます。")],
        [("猫の呼吸数カウンター", "/neko/kokyusu/", "寝ているときの呼吸を30秒タップして数えます", None),
         ("呼吸数の記録表（猫）", "/neko/kokyusu/kirokuhyo/", "寝ているときの呼吸数を1か月分。印刷できます", None),
         ("薬の飲ませ方と投薬チェック表", "/neko/kusuri/", "おやつで包む・直接飲ませる手順と、印刷できるチェック表", None),
         ("猫の甲状腺機能亢進症", "/neko/kojosen/", "心臓の壁が厚くなる原因のひとつ。症状・検査・4つの治療", None)],
        None,
        [("心雑音があると言われました。心臓病ですか？", "心雑音だけでは分かりません。健康な猫の30〜45％にも心雑音があるとされています（ACVIM）。反対に、心雑音がなくても心臓病の猫がいます。心エコーなどの検査について、獣医さんに相談してください。"),
         ("呼吸数は、何回なら大丈夫ですか？", "目安はその子によって違います。ACVIMは、心不全の治療中の猫で1分間に30回未満を目標としています。何回を超えたら連絡するかを、かかりつけの獣医さんに確認しておいてください。"),
         ("治りますか？", "肥大型心筋症を治す方法は、まだありません（Cornell大学）。症状が出ないまま過ごす猫も多くいます。高血圧や甲状腺の病気が原因のときは、その治療で心臓の状態がよくなることがあります。"),
         ("あとどのくらい生きられますか？", "このページでは扱いません。経過はその子によって大きく違います。"),
         no_judge, ("無料で使えますか？", "記録表とカウンターは無料で、登録なしで使えます。")],
        about=neko_shinzo_about(),
        sources=[SRC_ACVIM_CAT, SRC_CORNELL_HCM, SRC_CORNELL_CM, SRC_TUFTS_CAT, SRC_TUFTS_DYSP, SRC_TUFTS_COUGH, SRC_ICC_HEART])

    # 犬のてんかん（アプリは未提供）
    disease_hub("/inu/tenkan/", [("犬", "/inu/"), ("てんかん", "/inu/tenkan/")], "kojosen",
        "犬のてんかん｜原因・症状・検査・治療の流れと、おうちの記録",
        "犬のてんかんについて、3つに分けられる原因、発作の様子、病院で受ける検査、薬を始める目安と治療の流れ、食べ物やきっかけについて分かっていることを、大学と学会の資料からまとめました。印刷できる発作の記録表つき。",
        "犬のてんかん", "原因・症状・検査・治療の流れと、おうちの記録",
        "犬のてんかんについて、<b>原因・症状・検査・治療の流れ</b>を、Cornell大学やIVETF（国際獣医てんかん特別委員会）の資料などからまとめました。<br>後半に、発作の記録のしかたと記録表を載せています。",
        [("発作の日付・時刻・続いた時間", "時計を見て、始まりと終わりを残します。"),
         ("発作の様子", "全身か体の一部か、意識はあったか。動画があると、そのまま見せられます。"),
         ("前とあとの様子", "落ち着かない、ふらつく、よく食べるなど、どのくらい続いたかも。"),
         ("お薬", "飲ませた時刻。飲ませ忘れた日や、薬が変わった日も残します。"),
         ("発作のなかった月", "「0回」と書いておくと、薬の効き方が見えます。")],
        [("犬のてんかん 発作の記録表", "/inu/tenkan-kirokuhyo/", "発作が起きたらすることと、救急の目安。印刷できます", None),
         ("薬の飲ませ方と投薬チェック表", "/inu/kusuri/", "おやつで包む・直接飲ませる手順と、印刷できるチェック表", None)],
        None,
        [("犬のてんかんは治りますか？", "特発性てんかんは、ふつうは治すのではなく、薬で発作を減らしていく病気とされています（Tufts大学）。低血糖や中毒など、ほかの原因で起こった発作は、もとの問題が解決すればおさまります。"),
         ("発作が1回だけでした。薬は必要ですか？", "1回だけなら、すぐには始めないことが多いとされています（Cornell大学）。発作が長かった、続けて起きたなどの場合は別です。原因を調べるためにも、1回でも受診して相談してください。"),
         ("しばらく発作がありません。薬をやめてもいいですか？", "自己判断でやめないでください。急にやめると、発作が出ることがあります（IVETF）。減らすかどうかは、獣医さんが時期を見て決めます。"),
         ("あとどのくらい生きられますか？", "このページでは扱いません。経過はその子によって大きく違います。"),
         ("無料で使えますか？", "記録表は無料で、登録なしで使えます。")],
        about=inu_tenkan_about(),
        sources=[SRC_CORNELL_IE, SRC_CORNELL_SZ, SRC_IVETF, SRC_IVETF_DX, SRC_IVETF_TX, SRC_ACVIM_SZ, SRC_MERCK_EPI, SRC_TUFTS_EPI, SRC_TUFTS_EPIDIET])

    # ---- アプリのない病気（2026-12-20 追加） ----
    life = ("あとどのくらい生きられますか？", "このページでは扱いません。経過はその子によって大きく違います。")
    free_s = ("無料で使えますか？", "記録表とカウンターは無料で、登録なしで使えます。")
    OSHIKKO_I = ("犬のおしっこの回数と記録表", "/inu/oshikko/", "間隔と量の目安と、1か月分の記録表", None)
    INSUI_I = ("犬の飲水量の測り方と計算", "/inu/insuiryo/", "1日に飲んだ水を測って、体重1kgあたりの量を出します", None)
    KUSURI_I = ("薬の飲ませ方と投薬チェック表", "/inu/kusuri/", "おやつで包む・直接飲ませる手順と、印刷できるチェック表", None)

    disease_hub("/inu/cushing/", [("犬", "/inu/"), ("クッシング症候群", "/inu/cushing/")], "brand",
        "犬のクッシング症候群｜症状・検査・治療の流れと、おうちの記録",
        "犬のクッシング症候群（副腎皮質機能亢進症）について、水をたくさん飲む・お腹がふくらむなどの症状、原因、検査、薬による治療の流れ、薬が効きすぎたときのサインを、大学と学会の資料からまとめました。",
        "犬のクッシング症候群", "症状・検査・治療の流れと、おうちの記録",
        "犬のクッシング症候群について、<b>症状・原因・検査・治療の流れ</b>を、Cornell大学やAAHA（米国動物病院協会）の指針などからまとめました。<br>後半に、薬が合っているかを見るための記録のしかたを載せています。",
        [("水を飲む量", "薬が合っているかの、大きな手がかりになります。1日の量を測ります。"),
         ("おしっこの回数・夜中のおしっこ", "減ってきたか、失敗がなくなったかを残します。"),
         ("食欲", "増えすぎがおさまったか。<b>急に落ちたときは、すぐ連絡を。</b>"),
         ("ハアハアする・元気", "気づいた日にひとこと。"),
         ("毛と皮膚、お腹の写真", "月に1回、同じ向きで撮っておくと、変化が見えます。"),
         ("使っている薬すべて", "飲み薬だけでなく、目・耳・皮膚の薬も伝えます。")],
        [INSUI_I, OSHIKKO_I, KUSURI_I, ("犬の糖尿病", "/inu/tonyo/", "一緒に起こることがある病気。症状・検査・治療の流れ", None)],
        None,
        [("クッシング症候群は治りますか？", "多くは、薬で抑えながら生涯続ける治療になります。副腎の腫瘍を手術で取りのぞけた場合は、薬が要らなくなることがあります（Washington州立大学）。"),
         ("食事は変えたほうがいいですか？", "クッシング症候群のための食事をすすめる資料は、今回調べた大学や学会の資料には見つかりませんでした。血液中の脂肪が高い子もいるので、フードは獣医さんに相談してください。"),
         ("ステロイドの塗り薬でもなりますか？", "長く使うと、目や耳、皮膚に使う薬でも、同じ症状が出ることがあります（AAHA）。自己判断で急にやめず、獣医さんに相談してください。"),
         life, free_s],
        about=inu_cushing_about(),
        sources=[SRC_CORNELL_CUSH, SRC_AAHA_ENDO, SRC_MERCK_PDH, SRC_MERCK_PIT, SRC_TRILO, SRC_IL_CUSH,
                 ("Washington State University「What is Cushing's Disease?」", "https://hospital.vetmed.wsu.edu/2020/04/20/what-is-cushings-disease/", "副腎の腫瘍を手術したあと")])

    disease_hub("/inu/suien/", [("犬", "/inu/"), ("膵炎", "/inu/suien/")], "tonyo",
        "犬の膵炎｜症状・検査・治療の流れ・低脂肪の食事と、おうちの記録",
        "犬の膵炎について、吐く・食べない・お腹を痛がるなどの症状、検査、治療の流れ、低脂肪の食事の目安、おやつや食べ物の注意を、大学などの資料からまとめました。食べた量と症状の記録のしかたつき。",
        "犬の膵炎", "症状・検査・治療の流れ・食事と、おうちの記録",
        "犬の膵炎について、<b>症状・検査・治療の流れ・食事</b>を、Merck Veterinary ManualやTufts大学の資料などからまとめました。<br>後半に、再発に早く気づくための記録のしかたを載せています。",
        [("食べたものすべて", "フード、おやつ、拾い食い、食卓から落ちたものまで。"),
         ("食べた量", "「いつもの何割」で十分です。"),
         ("吐いた回数と便の様子", "日付と時刻、色や形も。"),
         ("お腹を痛がる姿勢・元気", "背中を丸める、触られるのを嫌がる、おいのりの姿勢など。"),
         ("体重と、水を飲む量", "やせてきた、水が増えたは、糖尿病などに気づく手がかりになります。")],
        [("犬の食事の記録表（腎臓病用のページ）", "/inu/jinzo/gohan-kirokuhyo/", "朝夜に食べた種類と割合を1か月分。印刷できます", None),
         INSUI_I, ("犬の糖尿病", "/inu/tonyo/", "膵炎のあとに起こることがある病気", None), KUSURI_I],
        None,
        [("膵炎は治りますか？", "軽いものは回復することが多いとされています。くり返す子や、慢性の子では、食事などで長く付き合っていきます。"),
         ("絶食させたほうがいいですか？", "家で自己判断の絶食はしないでください。絶食は、吐き気が抑えられないときに限るとされ、早めに食べさせるほうがよいとされています（Merck Veterinary Manual）。"),
         ("低脂肪のフードは、一生続けますか？", "中性脂肪が高い子や、くり返す子では長く続けます。一度きりなら、元のフードに戻せることもあります（Tufts大学）。時期は獣医さんと決めてください。"),
         life, free_s],
        about=inu_suien_about(),
        sources=[SRC_MERCK_PANC_OWN, SRC_MERCK_PANC, SRC_TUFTS_PANC, SRC_TUFTS_FAT, SRC_TUFTS_BLAND, SRC_CRIDGE, SRC_PANC_ZURICH, SRC_CORNELL_DIET])

    disease_hub("/inu/kikankyodatsu/", [("犬", "/inu/"), ("気管虚脱", "/inu/kikankyodatsu/")], "shinzo",
        "犬の気管虚脱｜咳の特徴・検査・グレード・治療の流れと、おうちの記録",
        "犬の気管虚脱について、ガーガーという咳の特徴、検査とグレード1〜4、薬・ステントなどの治療の流れ、ハーネスや体重管理などおうちでできることを、大学と学会の資料からまとめました。咳の記録のしかたつき。",
        "犬の気管虚脱", "咳の特徴・検査・グレード・治療の流れ",
        "犬の気管虚脱について、<b>咳の特徴・検査・グレード・治療の流れ</b>を、Cornell大学や米国獣医外科学会の資料などからまとめました。<br>後半に、咳の記録のしかたを載せています。",
        [("咳の動画", "診察室では出ないこともあるので、家で撮っておくと、そのまま見せられます。"),
         ("咳が出た時間ときっかけ", "興奮、食事や水、首輪、暑さ、散歩など。"),
         ("回数と、続いた長さ", "「多い・少ない」でも十分です。"),
         ("体重", "週に1回。減量中は、とくに大切な記録です。"),
         ("お薬", "飲ませた時刻と、咳が減ったかどうか。")],
        [("咳の記録表", "/inu/shinzo/seki-kirokuhyo/", "咳が出た時間帯・きっかけを1か月分。気管虚脱の子にも使えます", None),
         ("犬のカロリー計算", "/inu/calorie/", "体重から1日に必要なカロリーとフードの量", None),
         ("体型の早見表（BCS）", "/inu/bcs/", "肋骨・くびれ・お腹の線で、体型を9段階で見ます", None),
         ("犬の心臓病（僧帽弁閉鎖不全症）", "/inu/shinzo/", "咳の原因になるほかの病気。症状・検査・ステージ", None)],
        None,
        [("気管虚脱は治りますか？", "つぶれた軟骨が元に戻ることはなく、少しずつ進む病気とされています。多くの犬は、薬と暮らしの工夫で咳を減らせます（Cornell大学）。"),
         ("散歩はしてもいいですか？", "歩いてよい時間や強さは、その子の状態で変わるので、獣医さんに確認してください。暑い時間を避け、首輪ではなくハーネスを使います。"),
         ("手術は必要ですか？", "多くは、まず薬と体重管理で治療します。抑えられないときや、呼吸の危険があるときに、手術やステントを考えます。"),
         life, free_s],
        about=inu_kikan_about(),
        sources=[SRC_CORNELL_TRACHEA, SRC_MERCK_TRACH, SRC_ACVS_TRACH, SRC_IL_TRACH, SRC_TC110, SRC_STENT52])

    disease_hub("/neko/bokoen/", [("猫", "/neko/"), ("膀胱炎・尿路結石", "/neko/bokoen/")], "jinzo",
        "猫の膀胱炎・血尿・尿路結石｜症状・原因・治療の流れ・療法食はいつまで",
        "猫の膀胱炎（特発性膀胱炎）と尿路結石について、すぐ病院へ行くサイン、症状、原因の割合、検査、治療の流れ、ストルバイトの療法食をいつまで続けるか、トイレや水の工夫を、学会と大学の資料からまとめました。",
        "猫の膀胱炎・尿路結石", "症状・原因・治療の流れと、おうちの記録",
        "猫の膀胱炎と尿路結石について、<b>症状・原因・検査・治療の流れ</b>を、International Cat Careの2025年の指針や大学の資料からまとめました。<br>後半に、再発に早く気づくための記録のしかたを載せています。",
        [("おしっこの固まりの数と大きさ", "ふだんの数を知っておくと、再発に早く気づけます。"),
         ("最後にしっかり出た時刻", "出にくいときに、病院で必ず聞かれる大事な記録です。"),
         ("いきむ・鳴く・血が混じる", "動画や写真も役立ちます。"),
         ("食べたものと、水の量", "療法食以外に食べたものも残します。"),
         ("暮らしの変化", "来客、引っ越し、新しい猫、工事など。くり返す子では、きっかけが見えてくることがあります。")],
        [("猫のおしっこの回数と記録表", "/neko/oshikko/", "1日何回？目安と、1か月分のトイレの記録表", None),
         ("猫の飲水量の測り方と計算", "/neko/insuiryo/", "1日に飲んだ水を測って、体重1kgあたりの量を出します", None),
         ("猫の薬の飲ませ方と投薬チェック表", "/neko/kusuri/", "おやつで包む・直接飲ませる手順", None),
         ("猫の腎臓病（慢性腎臓病）", "/neko/jinzo/", "症状・検査・ステージ・治療の流れ", None)],
        None,
        [("膀胱炎は、自然に治りますか？", "特発性膀胱炎は、治療をしてもしなくても、多くは2〜7日でおさまるとされています。ただ、痛みが強く、オスでは尿道が詰まる危険があります。結石や感染との見分けも必要なので、受診してください。"),
         ("抗生物質は要りませんか？", "特発性膀胱炎では要りません（International Cat Care）。感染が確かめられたときに使います。"),
         ("ちゅ〜るなどで水分をとらせてもいいですか？", "療法食で治療しているときは、ほかの食べ物で効き目が弱くなることがあります。あげてよいか、獣医さんに確認してください。水の器を増やす、療法食をウェットにする方法もあります。"),
         life, free_s],
        about=neko_bokoen_about(),
        sources=[SRC_ICC_LUT25, SRC_ICC_FIC, SRC_ICC_FLUTD, SRC_ICC_BLOCK, SRC_CORNELL_FLUTD, SRC_MERCK_UE_CAT, SRC_MERCK_UROCAT, SRC_ACVIM_URO, SRC_OSU_LITTER, SRC_MERCK_ALLIUM])

    disease_hub("/inu/bokoen/", [("犬", "/inu/"), ("膀胱炎・尿路結石", "/inu/bokoen/")], "jinzo",
        "犬の膀胱炎・血尿・尿路結石｜症状・治療・ストルバイトの食事はいつまで",
        "犬の膀胱炎と尿路結石について、すぐ病院へ行くサイン、症状、検査、ストルバイトとシュウ酸カルシウムの違い、療法食をいつまで続けるか、おやつの注意を、大学と学会の資料からまとめました。",
        "犬の膀胱炎・尿路結石", "症状・検査・治療の流れと、おうちの記録",
        "犬の膀胱炎と尿路結石について、<b>症状・検査・治療の流れ・食事</b>を、Cornell大学やACVIM（米国獣医内科学会）の指針などからまとめました。<br>後半に、再発に早く気づくための記録のしかたを載せています。",
        [("おしっこの回数と量", "少しずつ何度もしていないか。"),
         ("色・におい・血", "気になる日は写真も。"),
         ("いきむ・痛がる", "最後にしっかり出た時刻も残します。"),
         ("お薬", "飲みきったかどうか。飲ませ忘れも、そのまま書きます。"),
         ("食べたものと水の量", "療法食以外に食べたものも残します。")],
        [OSHIKKO_I, INSUI_I, KUSURI_I, ("犬の糖尿病", "/inu/tonyo/", "膀胱炎をくり返す原因のひとつ", None)],
        None,
        [("膀胱炎は、ほうっておいても治りますか？", "治療しないと、細菌が腎臓に広がったり、結石の原因になったりすることがあります（Merck Veterinary Manual）。受診してください。"),
         ("クランベリーは効きますか？", "資料によって評価が分かれています。Tufts大学は大腸菌には期待できるかもしれないとし、Merck Veterinary Manualは根拠が弱いとしています。治療の代わりにはなりません。"),
         ("結石は、手術しないと取れませんか？", "種類と大きさによります。ストルバイトは療法食で溶かせることが多く、シュウ酸カルシウムは取り出します。手術以外の方法を選べることもあります（ACVIM）。"),
         life, free_s],
        about=inu_bokoen_about(),
        sources=[SRC_CORNELL_UTI, SRC_MERCK_CYST, SRC_MERCK_UE_DOG, SRC_ACVIM_URO, SRC_MERCK_URODOG, SRC_UCD_STONE, SRC_TUFTS_STONE, SRC_TUFTS_OXTREAT, SRC_MERCK_ALLIUM,
                 ("Tufts University Petfoodology「Can Diet Prevent or Treat Urinary Tract Infections in Dogs?」（2023年）", "https://sites.tufts.edu/petfoodology/2023/08/14/can-diet-prevent-or-treat-urinary-tract-infections-in-dogs/", "クランベリーについて")])

    disease_hub("/inu/kojosen/", [("犬", "/inu/"), ("甲状腺機能低下症", "/inu/kojosen/")], "kojosen",
        "犬の甲状腺機能低下症｜症状・検査・治療の流れと、おうちの記録",
        "犬の甲状腺機能低下症について、元気がない・太る・毛が薄くなるなどの症状、検査の見方、薬による治療の流れ、薬が多すぎるサイン、食べ物の疑問を、大学と学会の資料からまとめました。",
        "犬の甲状腺機能低下症", "症状・検査・治療の流れと、おうちの記録",
        "犬の甲状腺機能低下症について、<b>症状・検査・治療の流れ</b>を、Cornell大学やAAHA（米国動物病院協会）の指針などからまとめました。<br>後半に、薬が合っているかを見るための記録のしかたを載せています。",
        [("お薬を飲ませた時刻", "ごはんの前か後かも一緒に。検査の日に役立ちます。"),
         ("体重", "週に1回、同じ体重計で。"),
         ("元気・散歩の様子", "はじめの変化は、ここに出やすいとされています。"),
         ("毛と皮膚の写真", "月に1回、同じ場所を撮っておくと、変化が見えます。"),
         ("ほかに飲んでいる薬", "検査の数値に影響するものがあります。")],
        [KUSURI_I, ("犬のカロリー計算", "/inu/calorie/", "体重から1日に必要なカロリーとフードの量", None),
         ("体型の早見表（BCS）", "/inu/bcs/", "肋骨・くびれ・お腹の線で、体型を9段階で見ます", None), INSUI_I],
        None,
        [("甲状腺機能低下症は治りますか？", "足りないホルモンを薬で補う治療を、ふつうは生涯続けます。薬が合えば、元気や毛並みは戻ってくることが多いとされています。"),
         ("よくなったので、薬をやめてもいいですか？", "薬でホルモンを補っているので、よくなった状態が保たれています。自己判断でやめず、獣医さんに相談してください。"),
         ("猫の甲状腺の病気と同じですか？", "逆の病気です。猫では、ホルモンが出すぎる「甲状腺機能亢進症」が多く見られます。"),
         life, free_s],
        about=inu_kojosen_about(),
        sources=[SRC_CORNELL_HYPO, SRC_MERCK_THY, SRC_MERCK_HYPO, SRC_AAHA_ENDO, SRC_IODINE,
                 ("Merck Veterinary Manual「Goiter in Animals」", "https://www.merckvetmanual.com/endocrine-system/the-thyroid-gland/goiter-in-animals", "大豆やキャベツの仲間と甲状腺")])

    disease_hub("/inu/addison/", [("犬", "/inu/"), ("アジソン病", "/inu/addison/")], "brand",
        "犬のアジソン病｜症状・検査・治療の流れ・急に悪くなったときと、おうちの記録",
        "犬のアジソン病（副腎皮質機能低下症）について、すぐ病院へ行くサイン、はっきりしない症状、検査、生涯続ける治療、ストレスのあるときの備えを、大学と学会の資料からまとめました。",
        "犬のアジソン病", "症状・検査・治療の流れと、おうちの記録",
        "犬のアジソン病について、<b>症状・検査・治療の流れ・急に悪くなったとき</b>を、Cornell大学やAAHA（米国動物病院協会）の指針などからまとめました。<br>後半に、毎日の薬と注射の記録のしかたを載せています。",
        [("お薬を飲ませた時刻", "吐き出した、飲めなかったも、そのまま残します。"),
         ("注射の日と、次の予定日", "間隔がのびないように、カレンダーにも書いておきます。"),
         ("食欲・便・元気", "足りないサインは、ここに出やすいとされています。"),
         ("水を飲む量", "多すぎるサインの手がかりになります。"),
         ("ストレスのあった日", "留守番、来客、旅行、トリミングなど。薬をどうしたかも一緒に。")],
        [KUSURI_I, INSUI_I, OSHIKKO_I, ("犬の腎臓病（慢性腎臓病）", "/inu/jinzo/", "血液検査の結果が似ることがある病気", None)],
        None,
        [("アジソン病は治りますか？", "治すことはできませんが、足りないホルモンを補う治療を続ければ、多くの犬がよい状態で暮らせるとされています（Cornell大学）。"),
         ("散歩や運動はしてもいいですか？", "運動をどのくらいしてよいかを示した資料は、見つけられませんでした。その子の状態によるので、獣医さんに確認してください。"),
         ("塩分を足したほうがいいですか？", "食事や塩分についてのすすめは、今回調べた資料には見つかりませんでした。自己判断で足さず、獣医さんに聞いてください。"),
         life, free_s],
        about=inu_addison_about(),
        sources=[SRC_CORNELL_ADD, SRC_AAHA_ENDO, SRC_LATHAN, SRC_IL_ADD, SRC_ADDCRISIS, SRC_MERCK_ADR,
                 ("Washington State University「What is Addison's disease?」", "https://hospital.vetmed.wsu.edu/2021/06/28/what-is-addisons-disease/", "腎臓病と似ること")])

    # ---- 症状と、猫に多い病気・犬の認知症（2026-12-20 追加） ----
    N_OSHIKKO = ("猫のおしっこの回数と記録表", "/neko/oshikko/", "1日何回？目安と、1か月分のトイレの記録表", None)
    N_INSUI = ("猫の飲水量の測り方と計算", "/neko/insuiryo/", "1日に飲んだ水を測って、体重1kgあたりの量を出します", None)
    N_KUSURI = ("猫の薬の飲ませ方と投薬チェック表", "/neko/kusuri/", "おやつで包む・直接飲ませる手順", None)
    N_TAIJU = ("猫の体重 平均と標準", "/neko/taiju/", "品種別・オスメス別の目安と、子猫の週齢ごとの体重", None)
    N_TAION = ("猫の体温の測り方と記録表", "/neko/taion/", "平熱の範囲・測り方・印刷できる記録表", None)
    free_b = ("記録表は無料で使えますか？", "無料で、登録なしで印刷できます。コンビニのプリントでも使えます。")

    disease_hub("/inu/geri/", [("犬", "/inu/"), ("下痢・血便", "/inu/geri/")], "brand",
        "犬の下痢・血便｜元気があるとき・病院へ行く目安・食事と、便の記録表",
        "犬の下痢や血便について、すぐ病院へ行くサイン、元気があるときの様子の見かた、便の様子から考えられること、原因、食事、検査と治療を、大学などの資料からまとめました。印刷できる便の記録表つき。",
        "犬の下痢・血便", "病院へ行く目安・食事・便の記録表",
        "犬の下痢と血便について、<b>すぐ病院へ行くサイン・様子の見かた・原因・食事</b>を、Cornell大学やMerck Veterinary Manualの資料などからまとめました。<br>後半に、そのまま診察で見せられる<b>便の記録表</b>があります。",
        [("便の写真", "出てすぐに撮ります。色と形は、言葉より写真が伝わります。"),
         ("回数とかたさ", "1日に何回、どのくらいのやわらかさか。"),
         ("血・ゼリー状のもの", "鮮やかな赤か、黒っぽいか。"),
         ("食べたものすべて", "フード、おやつ、拾い食い。フードを替えた日も。"),
         ("吐いたか・元気・食欲", "時間も一緒に残すと、流れが伝わります。")],
        [("犬の膵炎", "/inu/suien/", "吐く・お腹を痛がる・食べないときに考える病気", None),
         ("犬のアジソン病", "/inu/addison/", "下痢や元気のなさをくり返すときに、調べることがある病気", None),
         ("犬が吐く", "/inu/haku/", "吐いたものの見かたと、吐いたときの記録表", None),
         OSHIKKO_I, KUSURI_I],
        None,
        [("下痢ですが、元気はあります。病院へ行くべきですか？", "元気も食欲もあり、血も混じらない軽い下痢は、自然におさまることが多いとされています。2日ほど続くとき、血が混じるとき、吐くとき、子犬やシニア犬、持病のある犬では、受診してください。"),
         ("ゼリー状の便が出ました。", "大腸の炎症で見られる粘液のことがあります（Merck Veterinary Manual）。続くとき、血が混じるときは、便か写真を持って受診してください。"),
         ("人の下痢止めや整腸剤を飲ませてもいいですか？", "飲ませないでください。人の下痢止めは、犬によっては害になります（Cornell大学）。整腸剤も、犬用のものを獣医さんに相談してください。"),
         ("散歩に行ってもいいですか？", "Cornell大学は、下痢のときは外へ出る機会を増やすよう書いています。運動は軽めに。うつる病気のこともあるので、便は必ず片づけ、ほかの犬との接触は避けてください。"),
         free_b],
        about=inu_geri_about(), sheet=stool_sheet("inu"),
        sources=[SRC_CORNELL_DGERI, SRC_MERCK_DGI, SRC_MERCK_AHDS, SRC_TUFTS_BLAND, SRC_TUFTS_CHRONIC, SRC_ENOVAT])

    disease_hub("/neko/geri/", [("猫", "/neko/"), ("下痢・血便", "/neko/geri/")], "brand",
        "猫の下痢・血便｜元気はあるとき・病院へ行く目安・原因と、便の記録表",
        "猫の下痢や血便について、すぐ病院へ行くサイン、元気はあるときの様子の見かた、血が少し混じるとき、原因、検査と治療を、大学と学会の資料からまとめました。印刷できる便の記録表つき。",
        "猫の下痢・血便", "病院へ行く目安・原因・便の記録表",
        "猫の下痢と血便について、<b>すぐ病院へ行くサイン・様子の見かた・原因・検査</b>を、Cornell大学やInternational Cat Careの資料からまとめました。<br>後半に、そのまま診察で見せられる<b>便の記録表</b>があります。",
        [("便の様子と写真", "かたさ、色、血やゼリー状のものが混じるか。"),
         ("回数と、いきんでいたか", "原因をしぼる手がかりになります（International Cat Care）。"),
         ("食べたもの", "フードを替えた日、新しいおやつも。"),
         ("体重", "週に1回。やせてきたら、早めに伝えます。"),
         ("暮らしの変化", "来客、引っ越し、新しい猫など。")],
        [N_TAIJU, N_INSUI, ("猫が吐く", "/neko/haku/", "吐いたものの見かた・毛玉と、吐いたときの記録表", None), ("猫の甲状腺機能亢進症", "/neko/kojosen/", "シニアの猫で、下痢・やせる・よく食べるときに考える病気", None), N_KUSURI],
        None,
        [("下痢ですが、元気も食欲もあります。", "始まったばかりで軽いなら、様子を見ることもあります。数日続くとき、血が混じるとき、子猫のとき、食欲が落ちたときは、受診してください。"),
         ("ゼリー状のものや、少しの血が混じります。", "腸が荒れているときに見られます。大量でなければ緊急とは限りませんが、受診は必要とされています（International Cat Care）。"),
         ("下痢のとき、ごはんを抜いたほうがいいですか？", "自己判断で抜かないでください。猫は、食べない状態が続くと肝臓の病気を起こすことがあります。食事の内容は、電話で獣医さんに確認してください。"),
         ("ちゅ〜るは、あげてもいいですか？", "原因によっては、決めたフード以外をあげないほうがよいことがあります。治療中は、獣医さんに確認してください。"),
         free_b],
        about=neko_geri_about(), sheet=stool_sheet("neko"),
        sources=[SRC_CORNELL_CGERI, SRC_ICC_GERI, SRC_CORNELL_LIPID])

    disease_hub("/neko/benpi/", [("猫", "/neko/"), ("便秘", "/neko/benpi/")], "jinzo",
        "猫の便秘｜何日出ないと病院？原因・治療・おうちでできることと、便の記録表",
        "猫の便秘について、おしっこが出ない緊急の状態との見分け、何日で受診するか、症状、腎臓病などの原因、検査と治療、トイレと水分の工夫を、大学と学会の資料からまとめました。印刷できる便の記録表つき。",
        "猫の便秘", "受診の目安・原因・治療の流れと、便の記録表",
        "猫の便秘について、<b>受診の目安・原因・治療の流れ・おうちでできること</b>を、Cornell大学やInternational Cat Careの資料からまとめました。<br>後半に、出た日と様子を残す<b>便の記録表</b>があります。",
        [("便が出た日", "出なかった日も、空欄のまま残すと間隔が分かります。"),
         ("大きさとかたさ", "小さく固いか、いつもどおりか。写真も役立ちます。"),
         ("いきみ・鳴き声", "動画があると、便かおしっこかの見分けにも役立ちます。"),
         ("おしっこの固まり", "必ず一緒に確かめます。"),
         ("水とごはんの量", "ウェットフードに変えた日も書いておきます。")],
        [N_OSHIKKO, N_INSUI, ("猫の腎臓病（慢性腎臓病）", "/neko/jinzo/", "便秘になりやすい病気。症状・検査・ステージ・治療の流れ", None), N_KUSURI],
        'うんち・おしっこ・ごはん・体重・皮下点滴をワンタップで記録して、先生に見せるPDFにまとめるなら、<a href="/nyanjin/">にゃん腎ノート</a>（猫の腎臓病の記録アプリ）があります。',
        [("便秘は、ほうっておくと治りますか？", "くり返すと、腸が広がって動きにくくなることがあります（International Cat Care）。Cornell大学も、進ませないためにしっかり治療することが大切としています。早めに相談してください。"),
         ("かぼちゃは効きますか？", "食物繊維の一つとして、Cornell大学の資料に名前があります。ただ、足しすぎると下痢になり、栄養の吸収にも影響します。持病のある猫もいるので、あげる前に獣医さんに聞いてください。"),
         ("ちゅ〜るで水分をとらせてもいいですか？", "水分を増やす考え方は合っていますが、療法食を食べている猫では、ほかの食べ物を避けたほうがよいことがあります。獣医さんに確認してください。"),
         ("便秘で吐くことはありますか？", "重い便秘では、食欲が落ちて吐くことがあります（International Cat Care）。吐いているときは、早めに受診してください。"),
         free_b],
        about=neko_benpi_about(), sheet=stool_sheet("neko"),
        sources=[SRC_CORNELL_BENPI, SRC_ICC_BENPI, SRC_MERCK_DGI, SRC_AAFP_BEHAV])

    disease_hub("/neko/kaze/", [("猫", "/neko/"), ("猫風邪・くしゃみ", "/neko/kaze/")], "tonyo",
        "猫風邪・猫のくしゃみ｜症状・治るまでの日数・うつる？治療の流れ",
        "猫風邪と猫のくしゃみについて、すぐ病院へ行くサイン、原因のウイルス、くしゃみだけのとき、治るまでの日数、治療、ほかの猫や人にうつるか、おうちでできることを、大学と学会の資料からまとめました。",
        "猫風邪・くしゃみ", "症状・治るまでの日数・うつる？・治療の流れ",
        "猫風邪と、猫のくしゃみについて、<b>症状・原因・治るまでの日数・うつり方</b>を、Cornell大学やInternational Cat Careの資料などからまとめました。<br>後半に、診察で伝えやすい記録のしかたを載せています。",
        [("食べた量・飲んだ水", "「いつもの何割」で十分です。いちばん大切な記録です。"),
         ("くしゃみの回数と時間", "連続で出るときは、動画を撮っておきます。"),
         ("鼻水・目やにの色", "透明か、黄色や緑か、血が混じるか。片方だけかも。"),
         ("体温", "測り慣れている猫だけ。無理はしません。"),
         ("お薬と点眼", "差した時刻と、できなかった回も。")],
        [N_TAION, ("猫の呼吸数カウンター", "/neko/kokyusu/", "寝ているときの呼吸を30秒タップして数えます", None), N_KUSURI,
         ("猫の口内炎・歯周病", "/neko/konaien/", "カリシウイルスが関わることもある、口の病気", None)],
        None,
        [("猫風邪は、自然に治りますか？", "軽ければ5〜10日ほどで自然におさまることが多いとされています（Merck Veterinary Manual）。ただ、子猫や、食べない猫、目の症状がある猫では重くなることがあるので、受診してください。"),
         ("くしゃみを連発します。", "何日も続く、鼻水や目やにが出る、血が混じるときは受診してください。たまに続けて出るだけで元気なら、動画を撮って、次の健診で見せる方法もあります。"),
         ("治ったのに、またくしゃみが出ます。", "猫ヘルペスウイルスは、治ったあともほとんどの猫の体に残り、ストレスなどでまた出ることがあります（International Cat Care）。"),
         ("室内だけの猫でも、かかりますか？", "かかることがあります。ウイルスを持つ猫との接触のほか、服や物についてくることもあります（International Cat Care）。ワクチンは獣医さんに相談してください。")],
        about=neko_kaze_about(),
        sources=[SRC_ICC_FLU, SRC_CORNELL_RESP, SRC_MERCK_FRDC, SRC_MERCK_RHIN, SRC_CORNELL_POISON])

    disease_hub("/neko/konaien/", [("猫", "/neko/"), ("口内炎・歯周病", "/neko/konaien/")], "kojosen",
        "猫の口内炎・歯周病｜症状・原因・治療の流れ・抜歯でよくなる？",
        "猫の口内炎（慢性歯肉口内炎）と歯周病について、よだれや食べにくさなどの症状、原因、検査、薬と抜歯の治療の流れ、抜歯のあとの経過、歯みがきの始め方を、大学と学会の資料からまとめました。",
        "猫の口内炎・歯周病", "症状・原因・治療の流れと、おうちの記録",
        "猫の口内炎と歯周病について、<b>症状・原因・検査・治療の流れ・抜歯のあと</b>を、Cornell大学やInternational Cat Careの資料などからまとめました。<br>後半に、痛みの変化に気づくための記録のしかたを載せています。",
        [("食べた量と、フードの種類", "ドライを残してウェットは食べる、なども手がかりです。"),
         ("食べ方の動画", "首をかしげる、鳴く、こぼす様子は、動画がいちばん伝わります。"),
         ("体重", "週に1回。口の痛みは、体重に出やすい変化です。"),
         ("よだれ・口をこする", "気づいた日にひとこと。"),
         ("お薬", "飲ませた日と、食べ方が変わったかどうか。")],
        [N_TAIJU, ("猫のカロリー計算", "/neko/calorie/", "体重から1日に必要なカロリーとフードの量", None), N_KUSURI,
         ("猫エイズ・猫白血病", "/neko/aids-hakketsubyo/", "口内炎と関わることがあるウイルスの病気", None)],
        None,
        [("口内炎は、自然に治りますか？", "慢性歯肉口内炎は、数か月から何年も続く病気です。強い痛みがあるので、様子を見ずに受診してください。"),
         ("市販の薬を使ってもいいですか？", "人用の口内炎の薬や痛み止めは使わないでください。猫では中毒を起こすものがあります。"),
         ("歯を全部抜いても、食べられますか？", "多くの猫は、とてもよく慣れるとされています（International Cat Care）。手術のあとの食事は、病院の指示に合わせてください。"),
         ("ほかの猫にうつりますか？", "口内炎そのものではなく、関わるウイルス（カリシウイルス、猫エイズなど）がうつることがあります。多頭飼いでは、検査について相談してください。"),
         ("治療費はどのくらいですか？", "歯の本数や病院によって大きく違うため、このページでは金額を載せていません。麻酔前の検査、歯のX線、抜歯、入院を含めた見積もりを、先に聞いておくと安心です。")],
        about=neko_konaien_about(),
        sources=[SRC_ICC_DENTAL, SRC_CORNELL_DENTAL, SRC_FCGS, SRC_ICC_BRUSH, SRC_CORNELL_POISON])

    disease_hub("/neko/aids-hakketsubyo/", [("猫", "/neko/"), ("猫エイズ・猫白血病", "/neko/aids-hakketsubyo/")], "shinzo",
        "猫エイズ・猫白血病｜違い・うつり方・検査・一緒に暮らすときの注意",
        "猫エイズ（FIV）と猫白血病（FeLV）について、2つの違い、うつり方、感染したあとの経過、検査と再検査、ほかの猫との暮らし方、健診の間隔を、学会の指針と大学の資料からまとめました。保護猫を迎える方にも。",
        "猫エイズ・猫白血病", "違い・うつり方・検査・暮らし方",
        "猫エイズ（FIV）と猫白血病（FeLV）について、<b>違い・うつり方・検査・暮らし方</b>を、AAFP（全米猫獣医師協会）の指針やCornell大学の資料などからまとめました。<br>検査で陽性と言われた方、陽性の保護猫を迎えようと考えている方にも読んでいただけます。",
        [("体重", "体調が落ちる最初のサインになることが多いとされています（Cornell大学）。週に1回、同じ体重計で。"),
         ("食欲と、食べ方", "口の痛みに気づく手がかりになります。"),
         ("熱っぽさ・元気", "ぐったりする、隠れて出てこない、など。"),
         ("くり返す症状", "鼻水、目やに、下痢、皮膚。いつ始まり、何日続いたか。"),
         ("検査の日と結果", "検査の種類と日付を残しておくと、病院が変わっても伝わります。")],
        [N_TAIJU, N_TAION, N_KUSURI, ("猫の口内炎・歯周病", "/neko/konaien/", "症状・治療の流れ・抜歯のあと", None),
         ("猫風邪・くしゃみ", "/neko/kaze/", "症状・治るまでの日数・うつり方", None)],
        None,
        [("猫エイズは、人にうつりますか？", "うつりません。人のエイズ（HIV）と似た種類のウイルスですが、感染するのは猫の仲間だけで、人への感染や病気の証拠はないとされています（Cornell大学）。"),
         ("猫エイズや猫白血病は、治りますか？", "ウイルスを体からなくす治療は、今のところありません。ただ、猫白血病では、感染しても免疫が打ち勝つ猫がいます。起きた症状には、それぞれ治療をします。"),
         ("あとどのくらい生きられますか？", "このページでは扱いません。ウイルスの種類、感染の状態、ほかの病気によって大きく違います。AAFPは、陽性という結果だけで安楽死を決めるべきではないとしています。"),
         ("陽性の猫を迎えても大丈夫ですか？", "猫エイズだけなら、何年も元気に過ごす猫が多くいます。先に暮らしている猫がいるか、部屋を分けられるか、半年に1回の健診に通えるかを、団体や獣医さんと話してみてください。")],
        about=neko_retro_about(),
        sources=[SRC_AAFP_RETRO, SRC_CORNELL_FIV, SRC_ICC_FIV, SRC_ICC_FELV, SRC_JP_FIV, SRC_JP_RETRO])

    disease_hub("/inu/ninchisho/", [("犬", "/inu/"), ("認知症", "/inu/ninchisho/")], "kojosen",
        "犬の認知症｜症状・夜鳴き・検査・治療の流れと、おうちでできること",
        "犬の認知症（認知機能不全症候群）について、症状の6つの手がかり、夜鳴きや夜の歩き回りの原因、検査、治療の流れ、日課や寝床の工夫を、大学の資料と国内の調査からまとめました。夜の様子の記録のしかたつき。",
        "犬の認知症", "症状・夜鳴き・治療の流れと、おうちの工夫",
        "犬の認知症（認知機能不全症候群）について、<b>症状・夜鳴きの原因・検査・治療の流れ</b>を、Cornell大学の資料と、国内の調査などからまとめました。<br>後半に、夜の様子を診察で伝えるための記録のしかたを載せています。",
        [("夜に起きた時刻と、続いた長さ", "鳴いた、歩いた、のどちらだったかも。"),
         ("動画", "歩き方、鳴き方、すみで動けない様子。診察室では見せない姿です。"),
         ("粗相の回数と場所", "起きてすぐか、寝たままか。"),
         ("昼の過ごし方", "寝ていた時間、散歩の時間、遊んだか。"),
         ("お薬や工夫を始めた日", "その前とあとで、夜の様子が変わったかを比べます。")],
        [OSHIKKO_I, ("犬の年齢 人間換算", "/inu/nenrei/", "小型犬・中型犬・大型犬の早見表と計算ツール", None), KUSURI_I,
         ("犬のてんかん", "/inu/tenkan/", "けいれんや、ぼんやりする発作があるときに", None)],
        None,
        [("犬の認知症は、何歳からですか？", "決まった年齢はありません。国内の調査では、16歳以上でとくに多く見られました。シニアになったら、半年に1回の健診で、行動の変化も一緒に伝えてください。"),
         ("急に夜鳴きが始まりました。", "認知症はゆっくり進む病気です。急な変化は、痛み、膀胱炎、ホルモンの病気など、別の原因のことがあります。早めに受診してください。"),
         ("認知症は治りますか？", "治す方法は見つかっていません。食事、薬、暮らしの工夫で、進み方をゆるやかにし、過ごしやすくすることを目指します（Cornell大学）。"),
         ("サプリメントは効きますか？", "いくつかの成分が使われていますが、研究は少ないとされています（Cornell大学）。始める前に、今の薬との組み合わせを獣医さんに確認してください。"),
         life],
        about=inu_ninchi_about(),
        sources=[SRC_CORNELL_CDS, SRC_CORNELL_SENIOR, SRC_JP_NIGHT, SRC_TOKYO_CCD, SRC_AAHA_CCDS])

    # ---- 吐く（2026-12-20 追加） ----
    free_h = ("記録表は無料で使えますか？", "無料で、登録なしで印刷できます。")
    disease_hub("/neko/haku/", [("猫", "/neko/"), ("吐く", "/neko/haku/")], "brand",
        "猫が吐く｜毛玉・黄色い液・毎日でも元気なとき・病院へ行く目安と記録表",
        "猫が吐くときについて、すぐ病院へ行くサイン、元気はあるけれど吐くとき、黄色・白い泡・茶色など吐いたものの見かた、毛玉の頻度、食べてすぐ吐くとき、原因を、大学と学会の資料からまとめました。印刷できる記録表つき。",
        "猫が吐く", "病院へ行く目安・毛玉・吐いたものの見かたと、記録表",
        "猫が吐くときについて、<b>すぐ病院へ行くサイン・吐いたものの見かた・毛玉・原因</b>を、Cornell大学やMerck Veterinary Manualの資料などからまとめました。<br>後半に、そのまま診察で見せられる<b>吐いたときの記録表</b>があります。",
        [("吐いた日と時刻・回数", "「週に何回か」が、受診の大きな目安になります。"),
         ("吐いたものの写真", "毛玉か、フードか、液だけか。"),
         ("食べてからの時間", "すぐか、何時間もあとか、空腹のときか。"),
         ("吐く様子の動画", "嘔吐、吐き戻し、咳の見分けに役立ちます。"),
         ("体重・食欲・水の量", "じわじわ減る、増える、に気づけます。")],
        [N_TAIJU, N_INSUI, ("猫の腎臓病（慢性腎臓病）", "/neko/jinzo/", "シニアの猫で、吐く・やせる・水をよく飲むときに考える病気", None),
         ("猫の甲状腺機能亢進症", "/neko/kojosen/", "よく食べるのにやせる、吐くときに考える病気", None), N_KUSURI],
        '腎臓病の猫で、吐いた日・ごはん・体重・お薬を続けて残すなら、<a href="/nyanjin/">にゃん腎ノート</a>（猫の腎臓病の記録アプリ）があります。',
        [("毎日吐きますが、元気も食欲もあります。", "元気があっても、受診してください。Cornell大学は、週に1回より多く吐く猫は早めに診てもらうようすすめています。記録表と写真があると、診察が進みやすくなります。"),
         ("毛玉を吐くのは、いいことですか？", "1〜2週間に1回ほどなら珍しくないとされていますが（Cornell大学）、吐かないから悪いわけではありません。飲みこんだ毛の多くは、便と一緒に出ます。"),
         ("毛玉を吐かなくなりました。大丈夫ですか？", "元気と食欲があり、便が出ていれば、ふつうは心配ありません。えずくのに出ない、食べない、便が出ないときは、すぐ受診してください。"),
         ("吐いたあと、ごはんはいつあげますか？", "何時間と決めた資料はまちまちです。落ち着いてから少しだけ食べさせ、吐かなければ少しずつ戻します。くり返し吐く、食べないときは、先に病院へ連絡してください。"),
         ("ストレスで吐くことはありますか？", "不安から毛づくろいが増え、毛玉が増えることはあるとされています。ただ、ストレスと決める前に、病気がないかを調べてもらってください。"),
         free_h],
        about=neko_haku_about(), sheet=haku_sheet("neko"),
        sources=[SRC_CORNELL_CHAKU, SRC_CORNELL_HAIR, SRC_JFMS_HAIR, SRC_MERCK_VOMC, SRC_ICC_LILY, SRC_CORNELL_LIPID, SRC_CORNELL_DHAKU])

    disease_hub("/inu/haku/", [("犬", "/inu/"), ("吐く", "/inu/haku/")], "brand",
        "犬が吐く｜黄色い液・白い泡・未消化・元気なとき・病院へ行く目安と記録表",
        "犬が吐くときについて、すぐ病院へ行くサイン、元気があるとき、黄色い液や白い泡・茶色など吐いたものの見かた、朝の空腹で吐くとき、未消化のフード、吐いたあとの食事を、大学の資料からまとめました。印刷できる記録表つき。",
        "犬が吐く", "病院へ行く目安・吐いたものの見かたと、記録表",
        "犬が吐くときについて、<b>すぐ病院へ行くサイン・吐いたものの見かた・原因・吐いたあとの食事</b>を、Cornell大学やMerck Veterinary Manualの資料などからまとめました。<br>後半に、そのまま診察で見せられる<b>吐いたときの記録表</b>があります。",
        [("吐いた日と時刻・回数", "朝だけか、食後か、決まった時間か。"),
         ("吐いたものの写真", "色、量、フードが残っているか。"),
         ("食べてからの時間", "すぐか、何時間もあとか、空腹のときか。"),
         ("食べたものすべて", "おやつ、拾い食い、家族の食べ残しも。"),
         ("吐く様子の動画・便・元気", "嘔吐と吐き戻しの見分けに役立ちます。")],
        [("犬の下痢・血便", "/inu/geri/", "吐くのと一緒に下痢もあるとき。便の記録表つき", None),
         ("犬の膵炎", "/inu/suien/", "吐く・食べない・お腹を痛がるときに考える病気", None),
         INSUI_I, KUSURI_I],
        None,
        [("吐いたけれど元気です。様子を見てもいいですか？", "1回だけで、そのあと食欲も元気もいつもどおりなら、様子を見ることもあります。24時間を超えて吐く、1日に何度も吐く、週に1回でもくり返すときは、受診してください。"),
         ("吐いたあと、ごはんはいつあげますか？", "Cornell大学は、1回だけ吐いた犬では12時間ほど休ませてから、消化のよい食事を、としています。子犬、小型犬、持病のある犬は、先に病院へ電話してください。"),
         ("ストレスで吐くことはありますか？", "留守番や通院などのあとに吐く犬はいますが、色や回数だけでストレスと決めることはできません。くり返すときは、ほかの原因を調べてもらってください。"),
         ("草を食べて吐きます。", "たまになら、その場かぎりのことが多いとされています（Cornell大学）。回数が増えた、ほかの症状もあるときは受診してください。農薬や除草剤のかかった草は、食べさせないでください。"),
         free_h],
        about=inu_haku_about(), sheet=haku_sheet("inu"),
        sources=[SRC_CORNELL_DHAKU, SRC_MERCK_VOMD, SRC_IL_BVS, SRC_CORNELL_GDV, SRC_MERCK_FOOD, SRC_TUFTS_BLAND])

    # 子どもの食物アレルギー
    disease_hub("/kodomo/allergy/", [("子ども", "/kodomo/"), ("食物アレルギー", "/kodomo/allergy/")], "allergy",
        "子どもの食物アレルギー｜症状・検査・治療と管理の流れと、おうちの記録",
        "子どもの食物アレルギーについて、原因になりやすい食べ物、症状、病院での検査（血液検査・食物経口負荷試験）、必要最小限の除去という管理の考え方、成長にともなう経過を、国と学会の資料からまとめました。受診で見せやすい記録のしかたつき。",
        "子どもの食物アレルギー", "症状・検査・治療と管理の流れと、おうちの記録",
        "子どもの食物アレルギーについて、<b>症状・検査・治療と管理の流れ</b>を、厚生労働科学研究班の「診療の手引き」や日本アレルギー学会の資料などからまとめました。<br>後半に、毎日の食事や症状、負荷試験の経過を受診で見せやすい形で残すための記録のしかたとアプリを載せています。",
        [("食べたものと量", "はじめて食べたものは、日付と量を残しておきます。"),
         ("出た症状と、出るまでの時間", "どこに・どんな症状が・食べてからどのくらいで出たか。写真があると伝えやすくなります。"),
         ("負荷試験と、医師の指示による自宅での摂取", "いつ・何を・どのくらい食べて、どうだったか。指示された量と一緒に残します。"),
         ("預け先に伝えること", "園や学校、祖父母に伝える内容を、ひとつにまとめておくと引き継ぎやすくなります。")],
        [("離乳食のアレルギー反応と記録", "/kodomo/allergy/hannou/", "出るまでの時間・出る場所・救急の目安。印刷できる記録表つき", None),
         ("食物アレルギーの表示品目一覧", "/kodomo/allergy/hinmoku/", "28品目から29品目へ。義務9・推奨20とラベルの見かた", None),
         ("離乳食の食材チェック表", "/kodomo/rinyushoku/check/", "はじめて食べた日・量・様子。印刷できます", None)],
        '食べたもの・症状・負荷試験の経過を1冊にまとめ、受診用の食物日誌PDFや預け先向けの共有カードを作れるアプリが <a href="/arekko/">アレルギーっ子ノート</a> です。記録は無料・広告なし。',
        [("食べていい量を教えてくれますか？", "いいえ。食べる量や進め方は、かならず主治医の先生の指示に従ってください。このサイトとアプリは、量の判断をしません。"),
         ("症状が出たときの対応を教えてくれますか？", "対応は、主治医の先生から事前に指示を受けてください。このサイトとアプリは、記録のための道具です。"),
         ("血液検査で陽性でした。その食べ物はやめたほうがいいですか？", "検査が陽性というだけでは、食物アレルギーの診断にはなりません（アレルギーポータル）。陽性でも食べられる子どもは多いとされています。除くかどうかは、主治医の先生が問診や負荷試験とあわせて判断します。"),
         ("食物アレルギーは治りますか？", "鶏卵・牛乳・小麦のアレルギーの多くは、6歳までに食べられるようになるとされています（アレルギーポータル）。甲殻類・そば・ピーナッツ・木の実類は続きやすいとされています。その子の見通しは、主治医の先生に聞いてください。"),
         ("家で少しずつ食べさせて、慣らしてもいいですか？", "自己判断で行うのは危険です。原因かもしれない食べ物を自宅で試すことについて、アレルギーポータルは「絶対にやめましょう」と書いています。食べる量と進め方は、主治医の先生の指示に従ってください。"),
         free],
        about=kodomo_allergy_about(),
        sources=[SRC_FA_TEBIKI, SRC_FA_PORTAL, SRC_FA_CAA_SURVEY, SRC_FA_GL2021, SRC_FA_ERCA, SRC_FA_HOIKU, SRC_FA_EPIPEN])


# ---------- 記録表（印刷用） ----------
def sheet_html(head_rows, cols, legend, label="この記録表を印刷する（A4・1か月分）"):
    """印刷用の1か月分の表。印刷ボタンつき。"""
    ths = "".join("<th>%s</th>" % c for c in cols)
    trs = "\n".join("      <tr><td class=\"d\">%d</td>%s</tr>" % (d, "<td></td>" * len(cols)) for d in range(1, 32))
    head = ("      <tr><th rowspan=\"2\">日</th>" + "".join('<th colspan="%d">%s</th>' % (n, t) for t, n in head_rows) + "</tr>\n      <tr>" + ths + "</tr>") if head_rows else ("      <tr><th>日</th>" + ths + "</tr>")
    return "\n".join([
        '<div class="printbar noprint"><button class="btn" type="button" onclick="window.print()">%s</button></div>' % label,
        '<div class="sheet">',
        '  <div class="top">名前 <span>&nbsp;</span>　　<span style="min-width:70px">&nbsp;</span> 年 <span style="min-width:50px">&nbsp;</span> 月</div>',
        "  <table>", head, trs, "  </table>",
        '  <p class="legend">%s</p>' % legend,
        "</div>"])


def guide_html(sections):
    """読みものの本文。sections: (見出し, 中身のHTML または (項目, 説明) のリスト)。"""
    out = []
    for title, content in sections:
        out.append(sec(title))
        if isinstance(content, list):
            out.append('<ul class="karte">\n' + "\n".join("  <li><div><b>%s</b><p>%s</p></div></li>" % (a, b) for a, b in content) + "\n</ul>")
        else:
            out.append(content)
    return "\n".join(out)


def steps_html(items):
    return '<ol class="steps">%s</ol>' % "".join("<li>%s</li>" % x for x in items)


def sources_html(items):
    """出典: (名前, URL, 何に使ったか)。"""
    return (sec("出典") + '\n<ul class="sources">' +
            "".join('<li><a href="%s" rel="noopener">%s</a><small>%s</small></li>' % (u, n, w) for n, u, w in items) + "</ul>")


def body_map(face):
    """刺した場所・打った場所のメモ用に、上から見た体の輪郭だけを描く（場所は描かない）。"""
    head = ('<path d="M150 22L140 4L160 14Q170 11 180 14L200 4L190 22Q198 34 190 46Q170 58 150 46Q142 34 150 22Z"/>' if face == "cat"
            else '<path d="M152 26Q154 8 170 8Q186 8 188 26Q194 40 184 50Q170 58 156 50Q146 40 152 26Z"/><path d="M152 18Q140 22 142 36Q150 34 154 28Z"/><path d="M188 18Q200 22 198 36Q190 34 186 28Z"/>')
    tail = ('<path d="M170 262Q168 300 196 312" style="fill:none;stroke-width:9"/>' if face == "cat"
            else '<path d="M170 262Q172 288 182 300" style="fill:none;stroke-width:8"/>')
    return ('<svg class="bodymap" viewBox="0 0 340 330" role="img" aria-label="上から見た体の輪郭"><g style="fill:#fff;stroke:#555;stroke-width:2.5;stroke-linejoin:round;stroke-linecap:round">'
            '<ellipse cx="110" cy="92" rx="14" ry="22" transform="rotate(-30 110 92)"/><ellipse cx="230" cy="92" rx="14" ry="22" transform="rotate(30 230 92)"/>'
            '<ellipse cx="112" cy="244" rx="14" ry="24" transform="rotate(30 112 244)"/><ellipse cx="228" cy="244" rx="14" ry="24" transform="rotate(-30 228 244)"/>'
            + head + '<path d="M140 54Q170 44 200 54Q226 70 226 130Q228 200 214 246Q196 270 170 270Q144 270 126 246Q112 200 114 130Q114 70 140 54Z"/>'
            + tail + '</g><text x="170" y="326" text-anchor="middle" font-size="11" fill="#777">頭が上・しっぽが下（上から見たところ）</text></svg>')


def map_page(face, what):
    """記録表の2枚目: 場所のメモ。"""
    return "\n".join([
        '<div class="sheet sheet2">',
        '  <p class="s2h">%sのメモ（2枚目）</p>' % what,
        '  <div class="mapgrid">%s' % body_map(face),
        '  <div class="maplist"><p>獣医さんに教わった場所に○を書いて、記号をつけます。記録表にはこの記号を書きます。</p>',
        "".join('<p class="ml"><b>%s</b><span>&nbsp;</span></p>' % c for c in "ABCDEF"),
        '  <p>教わった順番・気をつけること</p><div class="memo"></div></div></div>',
        "</div>"])


DEFAULT_STEPS = ["印刷して、点滴やお薬の道具の近くに置きます。", "終わったら、その日の行に書き込みます。できなかった日は空欄のままで大丈夫です。",
                 "受診のときに、そのまま持っていくか、写真を撮って見せます。"]


def sheet_page(path, crumbs, color, title, desc, h1, tag, who, head_rows, cols, legend, back, qas,
               steps=None, guide=None, second="", disclaimer=None, sources=None, label=None):
    faq_html, faq_ld = faq(qas)
    body = "\n".join(x for x in [
        '<p class="intro noprint">%s</p>' % who,
        sheet_html(head_rows, cols, legend, **({"label": label} if label else {})),
        second,
        '<div class="noprint">',
        sec("使い方"),
        steps_html(steps or DEFAULT_STEPS),
        guide_html(guide or []),
        sec("アプリとまとめ"),
        appcard(back),
        sec("よくある質問"), faq_html,
        sources_html(sources) if sources else "",
        '<p class="disclaimer">%s</p>' % (disclaimer or "この記録表は、記録のための道具です。量・回数・刺す場所の判断はしません。かならず、かかりつけの獣医さんの指示に従ってください。"),
        "</div>",
    ] if x)
    write_page(path, title, desc, h1, tag, body, crumbs=crumbs, color=color, extra_ld=[faq_ld], article=True)


def build_sheets():
    for a in ("neko", "inu"):
        an, pet = ANIMAL[a], PET[a]
        suffix = "" if a == "neko" else "（犬）"
        icc = "International Cat Care" if a == "neko" else "International Cat Care（猫向けの資料）"
        fluid_tips = ["<b>輸液を温めておく。</b>ぬるま湯を入れたボウルに5〜10分つけて温められる、と説明されています（%s）。" % icc,
                      "<b>輸液のバッグは高いところに吊るす。</b>" + ("猫さんより90cmほど上が目安とされています（Zoetis）。" if a == "neko" else "体より60cm以上高いところが目安とされています（PetMD）。"),
                      "<b>なでる・声をかける・おやつで気をそらす。</b>終わるまでの数分のあいだ、ごはんやおやつで気をそらす方法が紹介されています（%s）。" % icc]
        if a == "neko":
            fluid_tips += ["<b>居場所を決める。</b>箱・キャリー・洗面台など、体がおさまる場所を使う方法が紹介されています（The Cat Doctor）。一人でするときは、両手が空くので助けになります。"]
        else:
            fluid_tips += ["<b>刺す場所は、毎回変える。</b>同じ場所に続けて入れないよう説明されています（PetMD）。2枚目の図に書いておくと、順番を確かめられます。"]
        app_j = ('スマートフォンで記録して、刺した場所の順番や量をグラフと一緒に残したい方は、<a href="/nyanjin/">にゃん腎ノート</a>（猫の腎臓病の記録アプリ）もあります。<br><a href="/neko/jinzo/hika-tenteki-qa/">皮下点滴の困りごとQ&amp;Aへ</a>　<a href="/neko/jinzo/">猫の腎臓病の記録のまとめへ</a>'
                 if a == "neko" else
                 '<a href="/inu/jinzo/">犬の腎臓病の記録のまとめへ</a><br>犬の腎臓病のための専用アプリは、いま準備を検討しています。')
        sheet_page("/%s/jinzo/hika-tenteki-kirokuhyo/" % a,
            [(an, "/%s/" % a), ("腎臓病", "/%s/jinzo/" % a), ("皮下点滴の記録表", "/%s/jinzo/hika-tenteki-kirokuhyo/" % a)], "jinzo",
            "%sの皮下点滴の記録表｜自宅での輸液の量・場所を1か月分（印刷用）" % an,
            "%sの皮下点滴（自宅での輸液）の記録表。量・刺した場所・様子を1か月分、A4で印刷できます。刺す場所の説明、一人でするときの工夫、点滴のあとのふくらみ、獣医さんに連絡する場面を、海外の飼い主向け資料から出典つきでまとめました。" % an,
            "%sの皮下点滴の記録表" % an, "量と刺した場所を、1か月分",
            "おうちで皮下点滴をしている%sのための記録表です。<br>毎回の量と刺した場所を残しておくと、指示どおりにできたか、同じ場所が続いていないかを自分で確かめられます。" % pet,
            None, ["時刻", "量（mL）", "刺した場所", "した人", "様子・メモ"],
            "刺した場所は、2枚目の図につけた記号（A・B・C…）で書きます。　指示された量 <span>&nbsp;</span> mL　／　回数 <span>&nbsp;</span>",
            app_j,
            [("1回の量や回数は、どのくらいですか？", "量と回数は、病院で指示された内容を記録表の下の欄に書いておきます。"),
             ("刺す場所は、どこがいいですか？", "資料で説明されている場所は、上の「皮下点滴をする場所」にまとめました。病院で教わった場所を2枚目の図に書いておくと、順番を記録できます。"),
             ("一人でやっている場合は？", "「した人」の欄は空欄で大丈夫です。家族で交代している場合は、だれがしたかを残しておくと引き継ぎやすくなります。"),
             ("うまく入らなかった日は、どう書けばいいですか？", "入った量と「途中で抜けた」「嫌がって中断した」などをそのまま書いておきます。"),
             ("印刷すると何枚になりますか？", "1枚目が1か月分の記録表、2枚目が刺した場所のメモです。2枚目は最初に1回書けば、毎月使い回せます。")],
            label="記録表と場所のメモを印刷する（A4・2枚）",
            sources=[SRC_ICC_FLUID] + ([SRC_ZOETIS_FLUID, SRC_CATDOCTOR] if a == "neko" else []) + [SRC_PETMD_FLUID],
            second=map_page("cat" if a == "neko" else "dog", "刺した場所"),
            guide=[
                ("記録しておくと、診察で役立つこと", [
                    ("指示された量と、実際に入った量", "途中で針が抜けた、漏れた、嫌がって中断した日は、入った量とそのときの様子をそのまま書きます。"),
                    ("刺した場所（記号で）", "毎回の場所を残しておくと、同じ場所が続いていないか、教わった順番どおりかを自分で確かめられます。"),
                    ("かかった時間と、%sの様子" % pet, "おとなしかった・嫌がった・途中で休んだ、など。続け方を先生と相談するときの材料になります。"),
                    ("点滴のあとに気づいたこと", "いつもと違うと感じたことがあれば、ひとことだけ。"),
                    ("輸液のパックと針の残り", "あと何回分あるかが分かると、次の受診や受け取りの日を決めやすくなります。"),
                ]),
                ("皮下点滴をする場所は、資料ではどう説明されているか",
                 '<p class="intro">飼い主向けの資料では、次のように説明されています。</p>'
                 + '<ul class="karte">\n' + "\n".join("  <li><div><b>%s</b><p>%s</p></div></li>" % x for x in [
                     ("首のうしろ〜肩甲骨のあたり", ("%sは、首のうしろの皮膚をつまみ上げ、できた「テント」の中に針を入れる、と説明しています。" % icc)
                      + ("Zoetisも、背中の肩甲骨のあいだがいちばん多いと説明しています。" if a == "neko" else "PetMDは、背中の皮膚の、左右の肩甲骨のあたりから挙げています。")),
                     ("背中の、肩甲骨から腰までのあいだ", "PetMDは、犬も猫も、左右の肩甲骨から左右の腰までの背中の皮膚を使い、毎回場所を変えると説明しています。"),
                     ("何か所に分けるかは、獣医さんが決める", "量・回数・1か所か何か所かは、獣医療チームが指示するものとされています（%s）。教わった場所を、2枚目の図に書いておきます。" % icc),
                 ]) + "\n</ul>"),
                ("落ち着いてする・一人でするときの工夫", steps_html(fluid_tips)),
                ("点滴のあとのふくらみ", '<p class="intro">入れた場所には、やわらかいふくらみができます。痛みはないはずで、数時間かけて吸収される、と説明されています（%s）。</p>' % icc),
                ("病院に確認・連絡するよう、資料に書かれていること", [
                    ("次の点滴の時間になっても、前の液がはっきり残っている", "足す前に、獣医療チームに確認するよう書かれています（%s）。" % icc),
                    ("刺した場所の腫れが引かない。かたい・熱い・痛がる", "すぐに相談するよう書かれています（%s）。" % icc),
                    ("輸液がにごっている・色が変わっている", "そのバッグは使わないよう書かれています（%s）。" % icc),
                ]),
                ("続けるためのコツ", steps_html([
                    "時間をだいたい決めておくと、%sも家族も流れに慣れやすくなります。" % pet,
                    "道具と記録表を、ひとつのかごや箱にまとめておきます。",
                    "家族で交代するときは、記録表を見れば前回の場所と量が分かるようにしておきます。",
                    "できなかった日があっても、空欄のままで大丈夫です。次の受診で「この日はできなかった」と伝えられます。"])),
            ])

        app_t = ('スマートフォンで記録して、1日の血糖の流れをグラフで見たい方は、<a href="/nyanto/">にゃん糖ノート</a>（猫の糖尿病の記録アプリ）もあります。<br><a href="/neko/tonyo/">猫の糖尿病の記録のまとめへ</a>'
                 if a == "neko" else
                 '<a href="/inu/tonyo/">犬の糖尿病の記録のまとめへ</a><br>犬の糖尿病のための専用アプリは、いま準備を検討しています。')
        sheet_page("/%s/tonyo/insulin-kirokuhyo/" % a,
            [(an, "/%s/" % a), ("糖尿病", "/%s/tonyo/" % a), ("インスリン注射の記録表", "/%s/tonyo/insulin-kirokuhyo/" % a)], "tonyo",
            "%sのインスリン注射の記録表｜打つ場所・時刻・単位を1か月分（印刷用）" % an,
            "%sのインスリン注射の記録表。朝夕の時刻・単位・打った場所・食べた量を1か月分、A4で印刷できます。打つ場所の説明、打てたか分からないとき、ごはんとのタイミング、低血糖のサインを、飼い主向け資料から出典つきでまとめました。" % an,
            "%sのインスリン注射の記録表" % an, "朝夕の時刻・単位・場所を、1か月分",
            "おうちでインスリンを打っている%sのための記録表です。<br>毎回の時刻・単位・打った場所を残しておくと、打ち忘れや二重打ちに気づきやすくなり、診察でもそのまま見せられます。" % pet,
            [("朝", 4), ("夕", 4), ("", 1)],
            ["時刻", "単位", "場所", "食べた量", "時刻", "単位", "場所", "食べた量", "血糖値・メモ"],
            "打った場所は、2枚目の図につけた記号（A・B・C…）で。食べた量は「全部・半分・少し・食べない」など。　インスリンの開封日 <span>&nbsp;</span>",
            app_t,
            [("インスリンの単位は、どう決めますか？", "単位は病院で指示されたものを書きます。この記録表は、打った単位を残しておくためのものです。"),
             ("打つ場所は、どこがいいですか？", "資料で説明されている場所は、上の「インスリンを打つ場所」にまとめました。病院で教わった場所を2枚目の図に書いておくと、順番を記録できます。"),
             ("食べなかったときは、どうすればいいですか？", "米国動物病院協会（AAHA）の飼い主向け資料は、獣医師の指示がないかぎり、食べていないときは打たずに病院へ電話するよう書いています。対応を前もって病院と決めておくと慌てません。記録表には、食べた量をそのまま書いておきます。"),
             ("打ったかどうか分からなくなったときは？", "飼い主向けの資料は、打てたか分からないときに2回目を打たないよう説明しています（International Cat Care）。打ちすぎるより、1回抜けるほうがよいとされています。気になるときは病院に電話してください。打ったらすぐ記録表に書く習慣にしておくと、こうした迷いを減らせます。"),
             ("印刷すると何枚になりますか？", "1枚目が1か月分の記録表、2枚目が打った場所のメモです。2枚目は最初に1回書けば、毎月使い回せます。")],
            label="記録表と場所のメモを印刷する（A4・2枚）",
            sources=([SRC_CORNELL_DM, SRC_ICC_DM] if a == "neko" else [SRC_VETSULIN_DOG, SRC_ICC_DM]) + [SRC_AAHA_OWNER, SRC_AAHA],
            second=map_page("cat" if a == "neko" else "dog", "打った場所"),
            guide=[
                ("記録しておくと、診察で役立つこと", [
                    ("打った時刻と単位", "打てなかった日、一部こぼれた日も、そのまま書いておきます。"),
                    ("打った場所（記号で）", "毎回の場所を残しておくと、同じ場所が続いていないかを自分で確かめられます。"),
                    ("食べた量と、食べた時刻", "注射の前後でどのくらい食べたか。「全部・半分・少し」で十分です。"),
                    ("血糖値は、測った時刻と一緒に", "同じ数値でも、測った時刻で意味が変わります。測った日は時刻も残します。"),
                    ("いつもと違う様子", "元気がない、ふらつく、など。気づいたことをひとこと。"),
                ]),
                ("インスリンを打つ場所は、資料ではどう説明されているか",
                 '<p class="intro">飼い主向けの資料では、次のように説明されています。</p>'
                 + '<ul class="karte">\n' + "\n".join("  <li><div><b>%s</b><p>%s</p></div></li>" % x for x in [
                     ("肩甲骨のあいだの、ゆるい皮膚" if a == "neko" else "背中の、肩甲骨のうしろから腰の手前まで", "Cornell大学 Feline Health Center と International Cat Care は、肩甲骨のあいだのゆるい皮膚をつまんで皮下に打つ、と説明しています。"
                      if a == "neko" else "犬用インスリンのメーカー（Merck）は、背中の真ん中から左右に2〜5cmほど離れた、肩甲骨のうしろから腰の手前までの皮膚を挙げています。"),
                     ("教わった場所を、図に書いておく", "病院で教わった場所と順番を、2枚目の図に書いておけます。") if a == "neko" else
                     ("左右を交互に", "同じ場所に続けて打つと効きにくくなることがあるため、左右を替え、打った場所を記録するようすすめています（Merck）。教わった場所は、2枚目の図に書いておけます。"),
                 ]) + "\n</ul>"),
                ("打てたか分からないときは、追加で打たない",
                 '<p class="intro">%s打ちすぎると、低血糖になる危険があります。心配なときは、病院に電話してください。</p>'
                 % ("International Cat Careは、うまく打てたか分からないときに2回目を打たないよう説明しています。多く打つより、1回抜けるほうがよいとされています。" if a == "neko" else
                    "犬用インスリンのメーカー（Merck）は、一部しか入らなかったときも打ち直さず、次の回にいつもの量を打つよう説明しています。International Cat Care（猫向けの資料）も、打てたか分からないときは2回目を打たない、としています。")),
                ("ごはんと注射のタイミング",
                 '<p class="intro">%sAAHAの飼い主向け資料は、<b>獣医師の指示がないかぎり、食べていないときはインスリンを打たず、病院に電話する</b>よう書いています。食べないとき・吐いたときにどうするかを、あらかじめ獣医さんと決めておきます。</p>'
                 % ("Cornell大学は、注射のときにごはんをあげるようすすめる獣医師が多いとしつつ、決定的な根拠はないとも書いています。" if a == "neko" else
                    "米国動物病院協会（AAHA）のガイドラインは、犬では同じ量のごはんを1日2回、注射のときにあげるとしています。")),
                ("低血糖のサインとして、資料に挙がっているもの",
                 '<p class="intro">元気がない、眠そうにしている、ふらつく、力が入らない、ふるえ、けいれんなど（AAHA%s）。注射のあとにこうした様子が見られたら、すぐにかかりつけの獣医さんに連絡してください。</p>'
                 % ("、Cornell大学" if a == "neko" else "")),
                ("打ち忘れ・二重打ちを防ぐために", steps_html([
                    "打ったら、その場ですぐに記録表に書きます。",
                    "家族で打つときは、記録表を1枚に決めて、冷蔵庫など全員が見る場所に貼ります。",
                    "打ったかどうか分からなくなったら、追加では打たず、病院に電話します。"])),
            ])


# ---------- 呼吸数カウンター ----------
COUNTER_T = {
    "ja": dict(count="タップした回数", time="残り秒", tap="呼吸1回ごとにタップ", start="はじめる（30秒）", reset="やりなおす", dark="画面を暗くする（夜用）",
               how=["ぐっすり寝ているときに数えます（起きている・興奮しているときは避けます）。", "胸やお腹が<strong>上がって下がる</strong>のを1回と数えます。",
                    "「はじめる」を押して、呼吸1回ごとに大きなボタンをタップします。30秒で止まり、2倍して1分あたりの回数を出します。"],
               note="記録はこのページには保存されません。",
               keep="記録を続けたいとき", faq="よくある質問", done="30秒で <strong>{n}回</strong>。1分あたり <strong>{m}回</strong> です。", cur="JPY"),
    "en": dict(count="Taps", time="Seconds left", tap="Tap once per breath", start="Start (30 sec)", reset="Reset", dark="Dim the screen (night mode)",
               how=["Count while your pet is sound asleep (not while awake or excited).", "One <strong>rise and fall</strong> of the chest or belly is one breath.",
                    "Press Start and tap the big button for each breath. It stops at 30 seconds and doubles the count for breaths per minute."],
               note="What's normal varies from pet to pet — ask your veterinarian what to watch for. This page is a counting tool and does not diagnose. Nothing is saved on this page.",
               keep="Keeping a daily log", faq="FAQ", done="<strong>{n}</strong> breaths in 30 seconds — <strong>{m}</strong> breaths per minute.", cur="USD"),
}


def counter_page(path, title, desc, h1, tag, crumbs, how_title, app, qas, extra="", alternates=None, lang="ja", guide=None, sources=None,
                 text=None, dur=30, mul=2, **kw):
    """text: COUNTER_T の文言を上書きする辞書（心拍数など、呼吸数以外を数えるとき）。dur 秒数えて mul 倍する。"""
    t = dict(COUNTER_T[lang], **(text or {}))
    parts = [
        '<div class="panel">',
        '  <div class="nums">',
        '    <div class="num"><b id="count">0</b><span>%s</span></div>' % t["count"],
        '    <div class="num"><b id="time">%d</b><span>%s</span></div>' % (dur, t["time"]),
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
        guide_html(guide or []),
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
    if sources:
        parts.append(sources_html(sources))
    msg = '<script>var MSG=%s;</script>' % json.dumps({"done": t["done"], "dur": dur, "mul": mul}, ensure_ascii=False)
    write_page(path, title, desc, h1, tag, "\n".join(p for p in parts if p), crumbs=crumbs, color="shinzo",
               extra_ld=lds, scripts=msg + COUNTER_JS, alternates=alternates, lang=lang, article=(lang == "ja" and bool(guide)), **kw)


def build_counters():
    qas = [("寝ているときの呼吸数は、何回くらいが目安ですか？", "大学の動物病院の資料では、寝ているとき・安静時は1分あたり15〜30回が通常で、続けて30回（病院によっては35回）を超えるときは獣医師に連絡するよう書かれています。その子に合った目安は、かかりつけで聞いておくと安心です。"),
           ("起きているときに数えてもいいですか？", "ぐっすり寝ているときに数えます。起きているときや動いたあとは、回数が変わりやすくなります。"),
           ("数えた回数は保存されますか？", "このページには保存されません。日付と一緒にメモしておくか、印刷できる呼吸数の記録表や記録アプリをお使いください。"),
           ("30秒ではなく、1分数えたほうがいいですか？", "どちらでも数えられます。30秒で数えるときは、このカウンターが2倍して1分あたりの回数を出します。"),
           ("1日に何回数えればいいですか？", "Texas A&M大学の資料では、利尿薬を使っている心不全の子は1日1回、症状のない心臓病では週に1〜2回とされています。毎日数えるなら、時間帯をそろえると比べやすくなります。")]
    app_dog = '毎日の回数を記録してグラフで見たいときは、犬の心臓病の記録アプリ <a href="/wanshin/">わん心ノート</a> を。暗い画面の夜用モードで数えて、そのまま記録できます。'
    for a in ("neko", "inu"):
        an, pet = ANIMAL[a], PET[a]
        sheet = "/%s/kokyusu/kirokuhyo/" % a
        app = (app_dog + '<br><a href="%s">印刷できる呼吸数の記録表</a>　<a href="/inu/shinzo/">犬の心臓病の記録のまとめへ</a>' % sheet
               if a == "inu" else
               '猫の呼吸数を毎日記録できる専用アプリは、いま準備を検討しています。それまでは、<a href="%s">印刷できる呼吸数の記録表</a>に日付と一緒に書いておくと、診察で見せられます。<br><a href="/neko/">猫の持病と、おうちの記録へ</a>' % sheet)
        purr = ("ゴロゴロと喉を鳴らしているときは、胸の動きが分かりにくくなります。おさまってから数えます。" if a == "neko"
                else "いびきや寝言、足をぴくぴく動かしているときは、落ち着いてから数えます。")
        skip = (("ゴロゴロと喉を鳴らしているとき", "ゴロゴロしているあいだは呼吸が速くなるため、おさまってから数えるよう書かれています（Tufts大学）。") if a == "neko"
                else ("ハアハアと口で息をしているとき（パンティング）", "パンティングのあいだは数えず、落ち着いてから数えるよう書かれています（Tufts大学）。"))
        acvim = "猫の心筋症についての米国獣医内科学会（ACVIM）の合意声明も、おうちで安静時・睡眠時の呼吸数を数えることをすすめ、30回未満を目安としています。" if a == "neko" else ""
        meyasu = ('<p class="intro">大学の動物病院が飼い主向けに出している資料では、犬も猫も、寝ているとき・静かに休んでいるときの呼吸数は<b>1分あたり15〜30回</b>が通常とされています（Texas A&M大学）。'
                  '<b>続けて30回を超える</b>ときは獣医師に連絡するよう書かれており、35回を基準にしている大学病院もあります（Tufts大学、Missouri大学）。%s</p>' % acvim
                  + '<ul class="karte">\n' + "\n".join("  <li><div><b>%s</b><p>%s</p></div></li>" % x for x in [
                      ("高かったら、まず数えなおす", "Texas A&M大学の資料は、数時間のうちに何回か数えなおし、高いままなら獣医師に連絡するようすすめています。"),
                      ("ふだんとの差も見る", "Missouri大学は、3日続けて2〜3割以上増えたときも、連絡の目安に挙げています。毎日の回数を並べておくと、この差に気づけます。"),
                      skip,
                      ("口を開けて息をしている・苦しそうなとき", "息をするのに力が要っているサインとされています（Tufts大学）。回数を数えるより先に、すぐ獣医師に連絡してください。"),
                      ("その子の目安は、先生に確認する", "30回より少なくても多いと判断されることがあるので、その子の基準を獣医師に聞くよう書かれています（Texas A&M大学）。聞いた回数を記録表に書いておきます。"),
                  ]) + "\n</ul>")
        freq = '<p class="intro">Texas A&M大学の資料では、心不全で利尿薬を使っている場合は1日1回、症状のない心臓病では獣医師の指示で週に1〜2回、とされています。</p>'
        guide = [
            ("資料にある、寝ているとき（安静時）の呼吸数の目安", meyasu),
            ("どのくらいの頻度で数えるか", freq),
            ("毎日、同じ条件で数えるコツ", [
                ("ぐっすり寝ているときに", "起きている・遊んだあと・興奮しているときは、回数が変わりやすくなります。寝入って少したってから数えます。"),
                ("時間帯をそろえる", "「夜、寝静まったあと」など、だいたい同じ時間帯にすると、日ごとに比べやすくなります。"),
                ("暑い・寒い、食べた直後は避ける", "部屋の温度や食後すぐは、回数が変わることがあります。いつもと条件が違った日は、メモに残しておきます。"),
                ("うまく数えられなかったら、もう一度", "途中で起きた、数え間違えた、と思ったら、落ち着いてからやりなおします。2回数えて、両方書いておいてもかまいません。"),
            ]),
            ("数えにくいときは", steps_html([
                "胸が見えにくいときは、横から目の高さを合わせて、お腹や脇腹の上下を見ます。",
                purr,
                "スマートフォンで30秒ほど動画を撮って、あとで再生しながら数える方法もあります。動画はそのまま診察で見せられます。"])),
            ("獣医さんに聞いておくと、安心なこと", [
                ("何回を超えたら連絡すればいいか", "目安はその子によって違います。聞いた回数を記録表のすみに書いておくと、夜にあわてずにすみます。"),
                ("どのくらいの頻度で数えるか", "毎日か、週に何回か、1日に何回か。数える時間帯の指定があれば、それに合わせます。"),
                ("夜や休みの日に心配なときの連絡先", "かかりつけが閉まっている時間の連絡先を、先に確かめておきます。"),
            ]),
            ("数えた回数の残し方", '<p class="intro">日付・時刻・1分あたりの回数・そのときの様子（寝ていた場所、いつもと違うこと）を書いておくと、診察で見せやすくなります。<a href="%s">印刷できる呼吸数の記録表（1か月分）</a>も使えます。</p>' % sheet),
        ]
        counter_page("/%s/kokyusu/" % a,
            "%sの呼吸数カウンター｜安静時・睡眠時の呼吸数の数え方と目安" % an,
            "寝ている%sの呼吸数（安静時呼吸数）を、30秒タップして数える無料カウンター。大学病院の資料にある目安（1分あたり15〜30回）、数え方・測り方のコツ、数える頻度、印刷できる記録表つき。インストール不要。" % an,
            "%sの呼吸数カウンター" % an, "寝ている%sの呼吸を、30秒タップして数えます。" % pet,
            [(an, "/%s/" % a), ("呼吸数カウンター", "/%s/kokyusu/" % a)], "%sの呼吸数の数え方・測り方" % an, app, qas, guide=guide,
            sources=[SRC_TAMU, SRC_TUFTS, SRC_MISSOURI] + ([SRC_ACVIM_CAT] if a == "neko" else []))
        back = ('<a href="/%s/kokyusu/">%sの呼吸数カウンター</a>で数えて、この表に書き込めます。' % (a, an)
                + ('<br>毎日の回数をグラフで見たいときは、犬の心臓病の記録アプリ <a href="/wanshin/">わん心ノート</a> もあります。' if a == "inu"
                   else '<br>猫の呼吸数を記録できる専用アプリは、いま準備を検討しています。'))
        sheet_page(sheet, [(an, "/%s/" % a), ("呼吸数カウンター", "/%s/kokyusu/" % a), ("呼吸数の記録表", sheet)], "shinzo",
            "%sの呼吸数の記録表｜寝ているときの呼吸数を1か月分（印刷用）" % an,
"寝ている%sの呼吸数（安静時・睡眠時呼吸数）を書き込む記録表。日付・時刻・1分あたりの回数・様子を1か月分。先生に聞いた「連絡の目安」を書く欄つき。A4で印刷できます。無料・登録なし。" % an,
            "%sの呼吸数の記録表" % an, "寝ているときの呼吸数を、1か月分",
            "おうちで%sの呼吸数を数えている方のための記録表です。<br>毎日同じ条件で数えた回数を並べておくと、変化に気づきやすくなり、診察でもそのまま見せられます。" % pet,
            [("1回目", 2), ("2回目（数えなおし・夜など）", 2), ("", 1)],
            ["時刻", "回数／分", "時刻", "回数／分", "寝ていた場所・様子・メモ"],
            "先生に聞いた連絡の目安: 1分あたり <span>&nbsp;</span> 回をこえたら　／　連絡先 <span>&nbsp;</span>",
            back,
            [qas[0],
             ("毎日書かないといけませんか？", "数えなかった日は空欄のままで大丈夫です。"),
             ("2回目の欄は何に使いますか？", "数えなおしたときや、朝と夜の2回数えるときに使います。1回だけなら空欄のままで大丈夫です。")],
            steps=["印刷して、%sがよく寝る場所の近くや冷蔵庫に貼っておきます。" % pet,
                   "<a href=\"/%s/kokyusu/\">呼吸数カウンター</a>などで数えたら、その日の行に時刻と1分あたりの回数を書きます。" % a,
                   "受診のときに、そのまま持っていくか、写真を撮って見せます。"],
            disclaimer="この記録表は、記録のための道具です。回数の良し悪しの判断はしません。体調のことは、かかりつけの獣医さんにご相談ください。",
            sources=[SRC_TAMU])
    # 犬猫共通（以前からあるURL。英語版と対になっている）
    counter_page("/tools/kokyu-counter/",
        "呼吸数カウンター｜犬猫の寝ているときの呼吸を30秒で数える",
        "寝ている犬や猫の呼吸数を、ブラウザで30秒タップして数えるカウンター。1分あたりの回数を自動で計算します。アプリのインストールは不要です。",
        "呼吸数カウンター", "寝ているわんちゃん・猫さんの呼吸を、30秒タップして数えます。",
        [("呼吸数カウンター", "/tools/kokyu-counter/")], "数え方", app_dog, None,
        extra='<p class="aside">猫と犬で分けたページもあります: <a href="/neko/kokyusu/">猫の呼吸数カウンター</a>／<a href="/inu/kokyusu/">犬の呼吸数カウンター</a>　<a href="/tools/breathing-counter/" lang="en">English</a></p>',
        alternates={"ja": "/tools/kokyu-counter/", "en": "/tools/breathing-counter/", "x-default": "/tools/kokyu-counter/"})


# ---------- 読みもの＋道具（2026-12 追加: 薬の飲ませ方・体型の早見表・飲水量） ----------
SRC_TAMU = ("Texas A&M University 獣医教育病院 循環器科「Home Breathing Rate Evaluation」",
            "https://vetmed.tamu.edu/hospital/wp-content/uploads/sites/15/2018/01/cardiology-home-breathing.pdf",
            "安静時・睡眠時の呼吸数の目安（15〜30回/分）、数え方、数えなおし、数える頻度")
SRC_TUFTS = ("Tufts University Cummings School「Monitoring Heart Disease Treatment at Home」",
             "https://vet.tufts.edu/foster-hospital-small-animals/specialty-services/cardiology/heartsmart/heart-disease-treatments/monitoring-heart-disease-treatment-home",
             "35回/分を超える・苦しそうなときは連絡、ハアハアしているとき・ゴロゴロ中は数えない、口を開けた呼吸")
SRC_MISSOURI = ("University of Missouri Veterinary Health Center「At-Home Monitoring of Pets with Heart Disease」",
                "https://vhc.missouri.edu/small-animal-hospital/cardiology/at-home-monitoring-of-pets-with-heart-disease/",
                "30〜35回/分未満、3日続けて2〜3割以上増えたとき・続けて35回を超えるときは連絡")
SRC_ACVIM_CAT = ("ACVIM consensus statement: cardiomyopathies in cats（J Vet Intern Med 2020）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC7255676/",
                 "猫の心筋症で、おうちでの安静時・睡眠時呼吸数の測定をすすめ、30回/分未満を目安としている")
SRC_ICC_FLUID = ("International Cat Care「How to give subcutaneous fluids to your cat」", "https://icatcare.org/articles/how-to-give-subcutaneous-fluids-to-your-cat",
                 "刺す場所、輸液の温め方、気をそらす工夫、ふくらみ、にごった輸液、獣医療チームに確認する場面")
SRC_PETMD_FLUID = ("PetMD「How to Give Subcutaneous Fluids to Dogs and Cats」", "https://www.petmd.com/general-health/how-give-subcutaneous-fluids-dogs-and-cats",
                   "刺す場所（背中の肩甲骨から腰まで）、場所を毎回変える、バッグの高さ")
SRC_VETSULIN_DOG = ("Merck Animal Health「Syringe Administration（Vetsulin・犬）」", "https://www.merck-animal-health-usa.com/hub/vetsulin/dogs/syringe-administration-canine/",
                    "打つ場所、左右を交互に、一部しか入らなかったときは打ち直さない")
SRC_AAHA_OWNER = ("AAHA「Does Your Pet Have Diabetes?」（飼い主向け）", "https://www.aaha.org/link/c95008b64a2c4184baf2dd0d97db3d64.aspx",
                  "食べていないときは、獣医師の指示がないかぎり打たずに電話する")
SRC_CORNELL_DM = ("Cornell Feline Health Center「Feline Diabetes」",
                  "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/feline-diabetes",
                  "打つ場所（肩甲骨のあいだ）、ごはんと注射のタイミング、低血糖のサイン")
SRC_ICC_DM = ("International Cat Care「Diabetes mellitus in cats」", "https://icatcare.org/articles/diabetes-mellitus-in-cats", "打つ場所、打てたか分からないときは追加で打たない")
SRC_AAHA = ("AAHA Diabetes Management Guidelines for Dogs and Cats（2018、2022更新）",
            "https://www.aaha.org/wp-content/uploads/globalassets/02-guidelines/diabetes/2018-aaha-diabetes-management-guidelines-2022-update.pdf",
            "低血糖のサイン、食べないとき・吐いたときの対応を事前に獣医師と決めておくこと")
SRC_ENV_BCS = ("環境省「飼い主のためのペットフード・ガイドライン」第4章", "https://www.env.go.jp/nature/dobutsu/aigo/2_data/pamph/petfood_guide_1808/pdf/6.pdf",
               "5段階のBCS、体重を量る頻度と量り方")
SRC_ENV_WATER = ("環境省「飼い主のためのペットフード・ガイドライン」第1章", "https://www.env.go.jp/nature/dobutsu/aigo/2_data/pamph/petfood_guide_1808/pdf/3.pdf",
                 "飲む水の量はフード・気温・運動量で変わること、水の置き方")
SRC_CORNELL = ("Cornell University College of Veterinary Medicine「Giving Your Cat Oral Medications」",
               "https://www.vet.cornell.edu/hospitals/pharmacy/consumer-clinical-care-guidelines-animals/giving-your-cat-oral-medications",
               "直接飲ませる手順、飲ませたあとの水（小さじ1杯・5〜6mL）、液体の薬の与え方")
SRC_AUBURN = ("Auburn University Veterinary Clinic「Cats and Medications」",
              "https://www.vetmed.auburn.edu/clinical-services/au-veterinary-clinic/cats-and-medications/",
              "おやつで包むときの大きさ、主食に混ぜないこと、投薬器の入れ方、液体の薬を少しずつ与えること")
SRC_WSAVA_CAT = ("WSAVA（世界小動物獣医師会）Body Condition Score 猫",
                 "https://wsava.org/wp-content/uploads/2025/06/WSAVA_BCSCat_BCSCat_Nutrition_250612.pdf", "9段階の体型の見かた（要約して日本語にしています）")
SRC_WSAVA_DOG = ("WSAVA（世界小動物獣医師会）Body Condition Score 犬",
                 "https://wsava.org/wp-content/uploads/2025/06/WSAVA_BCSCat_BCSDog_Nutrition_250612.pdf", "9段階の体型の見かた（要約して日本語にしています）")
SRC_WSAVA = ("WSAVA Global Nutrition Guidelines", "https://wsava.org/global-guidelines/global-nutrition-guidelines/", "体型の表の配布元")
SRC_OSBORNE = ("Osborne CA. The ins and outs of polyuria and polydipsia in veterinary practice. dvm360",
               "https://www.dvm360.com/view/ins-and-outs-polyuria-and-polydipsia-veterinary-practice", "1日あたりの飲水量の目安（犬 約90mL/kg、猫 約45mL/kg）")
SRC_DAVIES = ("Davies Veterinary Specialists「Polydipsia in Dogs and Cats」",
              "https://vetspecialists.co.uk/fact-sheets-post/polydipsia-in-dogs-and-cats-increased-drinking-fact-sheet/", "犬の飲水量の目安（教科書の範囲 20〜70mL/kg、100mL/kgを超えると明らかに多い）")


def build_kusuri():
    path = "/neko/kusuri/"
    crumbs = [("猫", "/neko/"), ("薬の飲ませ方", path)]
    qas = [("飲ませた直後に吐き出したら、もう一度あげていいですか？", "薬によって違うので、処方のときに聞いておくのがいちばんです。チェック表には「吐き出した」と書いておきます。"),
           ("薬を砕いて、ごはんに混ぜてもいいですか？", "割ったり砕いたりできない薬や、食事と一緒にしないほうがいい薬があります。処方のときに聞いておくと安心です。"),
           ("どうしても飲ませられません。", "無理を続けずに、病院に相談してみてください。薬の形（液体・小さい錠剤など）や回数を相談できる場合があります。チェック表で「飲めなかった日」を見せると、相談しやすくなります。"),
           ("チェック表には何を書けばいいですか？", "飲めたら○、吐き出したら×、半分くらいなら△など、家族で決めた印で十分です。薬の名前と量は、処方の袋から書き写しておきます。"),
           ("飲ませたあとの水は、どうやってあげますか？", "スポイトやシリンジ（針のない注射器）で、口の横から少しずつ入れます。水の代わりにごはんを少し食べさせる方法もあります。")]
    faq_h, faq_ld = faq(qas)
    body = "\n".join([
        '<div class="noprint">',
        '<p class="intro">薬を飲ませるのが難しい猫さんは、少なくありません。<br>大学の動物病院が飼い主向けに出している資料をもとに、おうちで試しやすい方法をまとめました。飲ませたかどうかを残す、印刷できるチェック表もつけています。</p>',
        guide_html([
            ("処方のときに聞いておくと安心なこと", [
                ("ごはんと一緒でいいか、空腹のときか", "薬によって、飲ませるタイミングが決まっていることがあります。"),
                ("割る・砕く・食べ物に混ぜてもいいか", "割ったり砕いたりできない薬もあります。おやつに包む前に確認します。"),
                ("吐き出したとき、飲めたか分からないときにどうするか", "もう一度あげていいかは、薬によって違います。先に聞いておくと、あわてずにすみます。"),
                ("飲ませやすい形がないか", "液体、小さい錠剤など、ほかの形に変えられる場合があります。"),
            ]),
            ("おやつで包んで飲ませる", steps_html([
                "やわらかいおやつや、薬を包むためのおやつで、錠剤をくるみます。大きさは<b>豆粒くらいまで</b>にすると飲み込みやすくなります。",
                "いつものごはん（主食）には混ぜないようすすめる資料があります。おやつを使います。",
                "薬によっては食べ物と一緒にしないほうがよいものもあるので、上の確認がすんでから包みます。"])),
            ("直接飲ませる手順", steps_html([
                "猫さんを呼ぶ前に、薬と水（スポイトやシリンジ）を全部用意しておきます。",
                "動いてしまう子は、タオルで体と前足をやさしく包みます。",
                "後ろか上から頭を支えて、あごが上を向くように、そっと頭を傾けます。",
                "下あごを指で軽く下げて、錠剤を舌のできるだけ奥へ、すばやく入れます。投薬器（ピルガン）を使うときは、口の横の、牙のうしろから入れます。",
                "口を閉じて、のどをやさしくなでるか、鼻先に軽く息を吹きかけると、飲み込みやすくなります。"])),
            ("飲ませたあとは、水かごはんを少し", '<p class="intro">錠剤やカプセルが食道にとどまらないように、飲ませた直後に<b>小さじ1杯ほど（5〜6mL）の水</b>をスポイトなどで与えるよう、大学の資料はすすめています。水の代わりに、ごはんを少し食べさせる方法もあります。水以外の液体を使うときは、薬と合うかを確かめてから、とCornell大学の資料にあります。</p>'),
            ("液体の薬は、少しずつ", steps_html([
                "シリンジの先を、口の横の、下の歯のすぐうしろに入れます。",
                "ゆっくり少しずつ押し出します。大人の猫が一度に飲み込めるのは0.5mLほどとされています。",
                "飲み込んだのを確かめてから、続きを入れます。"])),
        ]),
        '</div>',
        sec("投薬チェック表（印刷用）"),
        '<p class="hint noprint">飲めたら○、吐き出したら×など、家族で決めた印をつけます。薬の名前と量は、処方の袋から書き写してください。</p>',
        sheet_html([("薬1", 2), ("薬2", 2), ("薬3", 2), ("", 1)], ["朝", "夜"] * 3 + ["吐き出した・様子・メモ"],
                   "薬1 <span>&nbsp;</span>　薬2 <span>&nbsp;</span>　薬3 <span>&nbsp;</span>（名前と量は処方どおりに書き写します）　印: ○飲めた ×吐き出した △半分くらい",
                   label="投薬チェック表を印刷する（A4・1か月分）"),
        '<div class="noprint">',
        sec("アプリで記録する"),
        appcard('お薬の時刻にお知らせして、飲ませたかをワンタップで記録できるアプリもあります。甲状腺のお薬なら <a href="/nyanko/">にゃん甲ノート</a>、腎臓病のお薬と皮下点滴なら <a href="/nyanjin/">にゃん腎ノート</a>。記録は無料・広告なし。'),
        sec("よくある質問"), faq_h,
        sources_html([SRC_CORNELL, SRC_AUBURN]),
        '<p class="disclaimer">このページは、飼い主向けの資料をもとにした飲ませ方の紹介と、記録のための表です。薬の種類・量・回数・飲ませ方の判断はしません。かならず、かかりつけの獣医さんの指示に従ってください。</p>',
        "</div>"])
    ld = {"@context": "https://schema.org", "@type": "HowTo", "name": "猫に錠剤の薬を直接飲ませる手順", "inLanguage": "ja",
          "step": [{"@type": "HowToStep", "text": x} for x in [
              "薬と水（スポイトやシリンジ）を先に用意する", "動いてしまう子はタオルで体と前足を包む", "あごが上を向くように頭を傾ける",
              "錠剤を舌の奥へすばやく入れる", "口を閉じてのどをなでる", "直後に小さじ1杯ほどの水かごはんを少し与える"]]}
    write_page(path, "猫の薬の飲ませ方｜錠剤・液体のコツと投薬チェック表（印刷用）",
               "猫に錠剤・カプセル・液体の薬を飲ませる方法を、大学の動物病院の飼い主向け資料をもとにまとめました。おやつで包むコツ、投薬器の使い方、直接飲ませる手順、飲ませたあとの水。投薬チェック表（A4・無料）つき。",
               "猫の薬の飲ませ方と、投薬チェック表", "おやつで包む・直接飲ませる・飲ませたあとの水", body, crumbs=crumbs, color="kojosen",
               extra_ld=[faq_ld, ld], article=True)


BCS = {
    "neko": [("1", "", "短毛の猫なら肋骨がはっきり見える。お腹は強く引き締まり、脂肪がない。腰の骨や骨盤がすぐ分かる。"),
             ("2", "", "肋骨が見える。腰の骨がはっきり分かる。お腹の引き締まりが目立ち、脂肪がない。"),
             ("3", "", "肋骨が、ほとんど脂肪なしにすぐ触れる。腰の骨がはっきり分かる。肋骨のうしろのくびれがはっきりしている。"),
             ("4", "理想の範囲", "肋骨が、うすい脂肪ごしに触れる。くびれが分かる。お腹が少し引き締まっている。"),
             ("5", "理想の範囲", "全体のバランスがよい。肋骨がわずかな脂肪ごしに触れる。肋骨のうしろにくびれが見えるが、目立ちすぎない。お腹の脂肪は少ない。"),
             ("6", "", "肋骨が、少し多めの脂肪ごしに触れる。くびれとお腹の脂肪はあるが目立たない。お腹の引き締まりはない。"),
             ("7", "", "肋骨が、脂肪で触りにくい。くびれが見えにくい。お腹が少し丸く、脂肪がついている。"),
             ("8", "", "肋骨が触れない。くびれがない。お腹がはっきり丸く、腰のあたりにも脂肪がつく。"),
             ("9", "", "肋骨が厚い脂肪で触れない。腰・顔・足にも脂肪がつく。お腹がふくらみ、くびれがない。")],
    "inu": [("1", "", "肋骨・背骨・腰の骨が遠くからでも分かる。体脂肪が見当たらず、筋肉も明らかに落ちている。"),
            ("2", "", "肋骨・背骨・腰の骨がはっきり見える。脂肪が触れない。筋肉が少し落ちている。"),
            ("3", "", "肋骨がすぐ触れ、見えることもある。背骨の上側が見え、腰の骨が目立ってくる。くびれとお腹の引き締まりがはっきりしている。"),
            ("4", "理想の範囲", "肋骨が、うすい脂肪ごしにすぐ触れる。上から見てくびれがすぐ分かる。お腹が引き締まっている。"),
            ("5", "理想の範囲", "肋骨が、余分な脂肪なしに触れる。上から見ると肋骨のうしろにくびれ。横から見るとお腹が引き上がっている。"),
            ("6", "", "肋骨が、少し多めの脂肪ごしに触れる。上から見たくびれは分かるが目立たない。お腹の引き締まりはある。"),
            ("7", "", "肋骨が厚い脂肪で触りにくい。腰としっぽの付け根に脂肪がつく。くびれがほとんどない。"),
            ("8", "", "肋骨が、強く押さないと触れない。腰としっぽの付け根に厚い脂肪。くびれも引き締まりもなく、お腹がふくらむことも。"),
            ("9", "", "胸・背骨・しっぽの付け根に大量の脂肪。首や足にも脂肪がつく。くびれも引き締まりもなく、お腹がはっきりふくらむ。")],
}


def build_bcs():
    for a in ("neko", "inu"):
        an, pet = ANIMAL[a], PET[a]
        path = "/%s/bcs/" % a
        rows_h = "\n".join('    <tr%s><th>%s</th><td>%s</td></tr>' % (' class="ideal"' if t == "理想の範囲" else "", n, (("<b>%s</b>" % t) if t else "") + d)
                           for n, t, d in BCS[a])
        note6 = '<p class="aside">WSAVAの猫の表には「6は、年をとった猫などでは許容されることがある」という注があります。</p>' if a == "neko" else ""
        qas = [("うちの子のスコアは、自分で決めていいですか？", "おうちでの見立ては目安です。ずれやすいので、診察のときに先生と一緒に確かめて、その点数を基準にすると続けやすくなります。"),
               ("どのくらいの間隔で見ればいいですか？", "体重を量る日にあわせて、月に1回ほど見ると変化に気づきやすくなります。"),
               ("理想の範囲から外れていたら、ごはんを減らせばいいですか？", "持病によって気をつけることが違うので、ごはんを変える前に病院で相談するのがおすすめです。環境省のガイドラインも、本格的なダイエットは獣医師の指導のもとで、としています。"),
               ("毛が長くて、くびれが分かりません。", "見た目より、手で触った感じ（肋骨の触れ方、腰まわり）を中心に見ます。写真は、毛をなでつけて上と横から撮ると比べやすくなります。")]
        faq_h, faq_ld = faq(qas)
        body = "\n".join([
            '<p class="intro">ボディコンディションスコア（BCS）は、体に脂肪がどのくらいついているかを、見た目と触った感じで9段階に分ける目安です。<br>世界小動物獣医師会（WSAVA）の表を、%sの体を見るときの言葉にしてまとめました。体重と一緒に残しておくと、変化を診察で伝えやすくなります。</p>' % pet,
            sec("見るところは3つ"),
            '<ul class="karte">\n'
            '  <li><div><b>肋骨（触る）</b><p>胸の横を手のひらでやさしくなでて、肋骨がどのくらいの脂肪ごしに触れるかを確かめます。</p></div></li>\n'
            '  <li><div><b>くびれ（上から見る）</b><p>真上から見て、肋骨のうしろに腰のくびれがあるかを見ます。</p></div></li>\n'
            '  <li><div><b>お腹の線（横から見る）</b><p>横から見て、お腹が引き上がっているか、垂れているか、ふくらんでいるかを見ます。</p></div></li>\n'
            "</ul>",
            sec("%sの体型の早見表（9段階）" % an, "WSAVAの表では、4と5が理想の範囲です。数字が小さいほどやせ、大きいほど脂肪が多い側です。"),
            '<div class="tablewrap"><table class="bcs">\n    <tr><th>点</th><td><b>見え方・触れ方</b></td></tr>\n%s\n</table></div>' % rows_h,
            note6,
            sec("環境省の資料は5段階"),
            '<p class="intro">BCSには9段階と5段階があります。環境省の「飼い主のためのペットフード・ガイドライン」は5段階の表を載せていて、<b>BCS1 痩せ・BCS2 やや痩せ・BCS3 理想体重・BCS4 やや肥満・BCS5 肥満</b>としています。病院で言われた点数が何段階の表のものかを、あわせてメモしておくと、あとで比べやすくなります。</p>',
            sec("体重の量り方"),
            '<p class="intro">環境省のガイドラインは、体重を<b>週に1回ほど</b>量ることをすすめ、%sを抱いて体重計に乗り、自分の体重を引く方法を紹介しています。同じ体重計・同じ時間帯で量ると、変化が見やすくなります。</p>' % pet,
            sec("記録のしかた"),
            steps_html(["体重を量る日に、あわせてスコアをつけます（月に1回ほど）。",
                        "上からと横から、同じ場所・同じ向きで写真を撮っておくと、あとで比べられます。",
                        "診察のときに、先生にもスコアを見てもらい、ずれていれば先生の点数を基準にします。"]),
            '<p class="aside">体重とスコアは、<a href="/%s/">病気ごとの記録のまとめ</a>にある記録表やアプリにも書いておけます。</p>' % a,
            sec("よくある質問"), faq_h,
            sources_html([SRC_WSAVA_CAT if a == "neko" else SRC_WSAVA_DOG, SRC_WSAVA, SRC_ENV_BCS]),
            '<p class="disclaimer">このページは、体型を記録するための目安の紹介です。診断や、ごはんの量・内容の判断はしません。体重や体型が気になるときは、かかりつけの獣医さんにご相談ください。</p>'])
        write_page(path, "%sのBCS（ボディコンディションスコア）早見表｜9段階・5段階の体型の見かた" % an,
                   "%sの体型を見るBCS（ボディコンディションスコア）の早見表。肋骨の触れ方・上から見たくびれ・横から見たお腹の線を、WSAVAの9段階の表をもとに日本語でまとめました。環境省の5段階、体重の量り方、記録のしかたつき。" % an,
                   "%sの体型の早見表（BCS）" % an, "肋骨・くびれ・お腹の線で、9段階", body,
                   crumbs=[(an, "/%s/" % a), ("体型の早見表", path)], color="brand", extra_ld=[faq_ld], article=True)


WATER_JS = """<script>
(function(){
  var f=document.getElementById('wcalc'), out=document.getElementById('wout');
  function v(id){var x=parseFloat(String(document.getElementById(id).value).replace(',','.'));return isNaN(x)?null:x;}
  f.addEventListener('submit',function(e){e.preventDefault();
    var w=v('w'),p=v('put'),r=v('rest'),h=v('hrs')||24,ep=v('eput'),er=v('erest');
    if(!w||w<=0||p==null||r==null){out.textContent='体重・入れた量・残った量を入れてください。';out.hidden=false;return;}
    var ev=(ep!=null&&er!=null)?Math.max(0,ep-er):0, d=(p-r-ev)*24/h;
    if(d<0){out.textContent='残った量が入れた量より多くなっています。数字を確かめてください。';out.hidden=false;return;}
    out.innerHTML='1日あたり <strong>'+Math.round(d)+' mL</strong>、体重1kgあたり <strong>'+Math.round(d/w)+' mL</strong> です。'+(ev?'（蒸発分 '+Math.round(ev)+' mL を引いています）':'');
    out.hidden=false;});
})();
</script>"""


def build_insuiryo():
    for a in ("neko", "inu"):
        an, pet = ANIMAL[a], PET[a]
        path = "/%s/insuiryo/" % a
        if a == "neko":
            ref = '<p class="intro">獣医学の資料では、猫の1日の飲水量はふつう<b>体重1kgあたり約45mLまで</b>とされ、これを超えると「飲む量が多い」と扱われることが多いとされています（Osborne）。ドライフードかウェットフードかでも、飲む量は大きく変わります。</p>'
            weights, per = [2, 3, 4, 5, 6, 7], [("約45mL/kg", 45)]
        else:
            ref = '<p class="intro">獣医学の資料では、犬の1日の飲水量はふつう<b>体重1kgあたり約90mLまで</b>（Osborne）、教科書の範囲は20〜70mL/kgで、<b>100mL/kgを超えると明らかに多い</b>とされています（Davies）。資料によって幅があり、食事や運動、気温でも変わります。</p>'
            weights, per = [3, 5, 10, 15, 20, 30], [("約90mL/kg", 90), ("100mL/kg", 100)]
        th = "".join("<th>%s</th>" % x for x, _ in per)
        trs = "\n".join("    <tr><th>%dkg</th>%s</tr>" % (w, "".join("<td>%s mL</td>" % format(w * k, ",") for _, k in per)) for w in weights)
        table = '<div class="tablewrap"><table class="bcs wtab">\n    <tr><th>体重</th>%s</tr>\n%s\n</table></div>' % (th, trs)
        qas = [("ウェットフードの水分も入れますか？", "このページの計算は、器から飲んだ水だけです。ウェットフードを食べている子は、器から飲む量が少なくなることがあります。食事の内容も一緒にメモしておくと、先生に伝わりやすくなります。"),
               ("何頭も暮らしていて、1頭分が分かりません。", "器を分けられないときは、全体の量を記録しておき、そのことを先生に伝えます。"),
               ("目安より多かったら、水を減らしたほうがいいですか？", "水を減らすのはやめておきましょう。飲む量が多い・急に変わったと感じたら、記録を持って受診すると話が早く進みます。"),
               ("何日くらい測ればいいですか？", "1日だけだとばらつきが出やすいので、2〜3日続けて測ると、ふだんの量が分かりやすくなります。")]
        faq_h, faq_ld = faq(qas)
        body = "\n".join([
            '<p class="intro">「最近よく水を飲む気がする」とき、量を数字で残しておくと、診察で伝えやすくなります。<br>家で%sの1日の飲水量を測る方法と、体重1kgあたりの量を出す計算、資料にある目安をまとめました。</p>' % pet,
            sec("測り方"),
            steps_html(["計量カップで、決まった量の水を器に入れます（例: 500mL）。量を書いておきます。",
                        "同じ形の器にも同じ量を入れて、%sが届かない場所に置きます。これで蒸発した分が分かります。" % pet,
                        "だいたい24時間後に、両方の器の残りを計量カップで量ります。",
                        "ほかにも飲んでいる場所（別の器・お風呂場など）があれば、そちらも合わせます。",
                        "2〜3日続けて測ると、ふだんの量が分かりやすくなります。"]),
            sec("計算する"),
            '<form id="wcalc" class="calc">'
            '<label>体重<span><input id="w" inputmode="decimal" autocomplete="off"> kg</span></label>'
            '<label>器に入れた量<span><input id="put" inputmode="decimal" autocomplete="off"> mL</span></label>'
            '<label>器に残った量<span><input id="rest" inputmode="decimal" autocomplete="off"> mL</span></label>'
            '<label>測った時間<span><input id="hrs" inputmode="decimal" autocomplete="off" value="24"> 時間</span></label>'
            '<fieldset><legend>蒸発用の器（なくても計算できます）</legend>'
            '<label>入れた量<span><input id="eput" inputmode="decimal" autocomplete="off"> mL</span></label>'
            '<label>残った量<span><input id="erest" inputmode="decimal" autocomplete="off"> mL</span></label></fieldset>'
            '<button class="btn" type="submit">1日の量を計算する</button>'
            '<p id="wout" class="calc-out" role="status" hidden></p>'
            '<p class="aside">入れた数字はこのページから送られず、保存もされません。</p></form>',
            sec("資料にある、1日の飲水量の目安"), ref,
            '<p class="intro">環境省の「飼い主のためのペットフード・ガイドライン」は、飲む水の量はフードの種類・気温・運動量で大きく変わるとしています。%s</p>'
            % ("ドライフードを食べている猫には、飲み水を複数の場所に置くこともすすめています。" if a == "neko" else "ドライフードのときは、かならず新鮮な水をそばに置くよう書かれています。"),
            sec("体重ごとの早見表", "資料の目安（体重1kgあたり）を、体重ごとの1日の量にしたものです。"),
            table,
            '<p class="aside">これは文献の目安を掛け算したもので、その子にとって多いか少ないかを判断するものではありません。</p>',
            sec("記録しておくと、診察で役立つこと"),
            '<ul class="karte">\n'
            '  <li><div><b>測った日と、1日の量</b><p>計算した1日の量と、体重1kgあたりの量を、日付と一緒に。</p></div></li>\n'
            '  <li><div><b>食事の内容</b><p>ドライ・ウェット・手作りなど。変えた日があれば、その日付も。</p></div></li>\n'
            '  <li><div><b>おしっこの回数や量の変化</b><p>トイレの砂の固まりが大きい・多い、など気づいたこと。</p></div></li>\n'
            '  <li><div><b>気温や、いつもと違ったこと</b><p>暑かった日、よく遊んだ日など。</p></div></li>\n'
            "</ul>",
            '<p class="aside">記録表やアプリは、<a href="/%s/">%sの持病と、おうちの記録</a>にまとめています。</p>' % (a, an),
            sec("よくある質問"), faq_h,
            sources_html([SRC_OSBORNE] + ([SRC_DAVIES] if a == "inu" else []) + [SRC_ENV_WATER]),
            '<p class="disclaimer">このページは、飲んだ水の量を測って記録するための道具と、資料にある目安の紹介です。診断や、水の量の判断はしません。飲む量が気になるときは、記録を持ってかかりつけの獣医さんにご相談ください。</p>'])
        ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "%sの飲水量の計算" % an, "url": BASE + path,
              "applicationCategory": "HealthApplication", "operatingSystem": "Any", "inLanguage": "ja",
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}, "publisher": ORG, "dateModified": TODAY}
        write_page(path, "%sの飲水量の目安と測り方｜体重別の早見表と計算ツール" % an,
                   "%sが1日に飲む水の量（飲水量）の目安と、家での測り方。体重1kgあたりの量を出す計算ツールと、獣医学の資料にある目安を体重別にした早見表つき。蒸発分の引き方、診察で伝えることも。無料・登録なし。" % an,
                   "%sの飲水量の測り方と計算" % an, "1日に飲んだ水を、体重1kgあたりで", body,
                   crumbs=[(an, "/%s/" % a), ("飲水量の測り方", path)], color="brand", extra_ld=[faq_ld, ld], scripts=WATER_JS, article=True)


# ---------- 年齢の人間換算（犬・猫） ----------
SRC_ENV_AGE = ("環境省 パンフレット「健康で長〜く一緒に暮らすために！」p.7「人間の年齢に換算した犬・猫の年齢の目安」",
               "https://www.env.go.jp/nature/dobutsu/aigo/2_data/pamph/h2509a/07.pdf", "早見表と計算の数字（1〜17歳）")
SRC_AAHA_DOG_LIFE = ("AAHA「2019 Canine Life Stage Guidelines」Canine life stage definitions",
                     "https://www.aaha.org/resources/life-stage-canine-2019/canine-life-stage-definitions/", "犬のライフステージ（シニアは推定寿命の最後の25%）")
SRC_AAHA_CAT_LIFE = ("AAHA/AAFP「2021 Feline Life Stage Guidelines」",
                     "https://www.aaha.org/aaha-guidelines/2021-aahaaafp-feline-life-stage-guidelines/", "猫のライフステージ（子猫・若年・成猫・シニア）と受診の間隔")
SRC_WANG = ("Wang T, et al. Quantitative Translation of Dog-to-Human Aging by Conserved Remodeling of the DNA Methylome. Cell Systems 2020",
            "https://doi.org/10.1016/j.cels.2020.06.006", "「1年＝7年」ではないことを示した研究の例（ラブラドール）")

# 環境省の表: 犬猫の年齢 -> (大型犬, 小・中型犬と猫)
AGE_TABLE = [(n, 12 + 7 * (n - 1), 15 if n == 1 else 24 + 4 * (n - 2)) for n in range(1, 18)]

NENREI_JS = """<script>
(function(){
  var f=document.getElementById('acalc'), out=document.getElementById('aout');
  function num(id){var e=document.getElementById(id); if(!e)return 0; var x=parseFloat(String(e.value).replace(',','.')); return isNaN(x)?null:x;}
  function human(age,big){ /* 環境省の表の決まり（1歳以降） */
    if(big) return 12+7*(age-1);
    return age<2 ? 15+9*(age-1) : 24+4*(age-2);
  }
  f.addEventListener('submit',function(e){e.preventDefault();
    var y=num('ay'), m=num('am')||0, s=document.getElementById('asize'), big=s&&s.value==='big';
    if(y==null||y<0||m<0||m>11){out.textContent='年齢（歳）を入れてください。月は0〜11で入れます。';out.hidden=false;return;}
    var age=y+m/12;
    if(age<1){out.textContent='1歳未満は、もとにしている環境省の表にありません。1歳で人間の'+(big?'12':'15')+'歳ごろとされています。';out.hidden=false;return;}
    var h=Math.round(human(age,big)), note=age>17?'（表は17歳まで。それより先は同じ増え方で延ばした目安です）':'';
    out.innerHTML='人間でいうと <strong>約'+h+'歳</strong> です。'+note;
    if(window.gtag)gtag('event','tool_use',{tool:'nenrei'});
    out.hidden=false;});
})();
</script>"""


def age_form(a):
    size = ('<label>体の大きさ<span><select id="asize"><option value="small">小型犬・中型犬</option>'
            '<option value="big">大型犬</option></select></span></label>') if a == "inu" else ""
    return ('<form id="acalc" class="calc">'
            '<label>年齢<span><input id="ay" class="short" inputmode="decimal" autocomplete="off"> 歳 '
            '<input id="am" class="short" inputmode="numeric" autocomplete="off" placeholder="0"> か月</span></label>'
            + size +
            '<button class="btn" type="submit">人間の年齢にする</button>'
            '<p id="aout" class="calc-out" role="status" hidden></p>'
            '<p class="aside">入れた数字はこのページから送られず、保存もされません。</p></form>')


def build_nenrei():
    for a in ("inu", "neko"):
        an, pet = ANIMAL[a], PET[a]
        path = "/%s/nenrei/" % a
        if a == "inu":
            th = "<tr><th>犬の年齢</th><th>小型犬・中型犬</th><th>大型犬</th></tr>"
            trs = "\n".join("    <tr><th>%d歳</th><td>%d歳</td><td>%d歳</td></tr>" % (n, s, b) for n, b, s in AGE_TABLE)
            rule = ('<ul class="karte">\n'
                    '  <li><div><b>小型犬・中型犬</b><p>1歳で15歳、2歳で24歳。そのあとは<b>1年に4歳ずつ</b>増えます。</p></div></li>\n'
                    '  <li><div><b>大型犬</b><p>1歳で12歳。そのあとは<b>1年に7歳ずつ</b>増えます。大きい犬ほど、年のとり方が早いとされています。</p></div></li>\n'
                    '</ul>\n<p class="aside">表には体重での区切りは書かれていません。ゴールデン・レトリーバーやラブラドール・レトリーバーのような体の大きい犬種は大型犬、迷うときは両方の数字を見ておくと目安になります。</p>')
            rule += "\n" + sec("小型犬・中型犬・大型犬は、何歳で人間の何歳？") + "\n" + table(
                ["人間でいうと", "小型犬・中型犬", "大型犬"],
                [("40歳ごろ", "6歳", "5歳"), ("60歳ごろ", "11歳", "8歳"), ("80歳ごろ", "16歳", "11歳")]) + (
                '\n<p class="aside">早見表から、いちばん近い年齢を選んだものです。10歳なら、小型犬・中型犬は56歳、大型犬は75歳。年を重ねるほど差が開きます。</p>')
            stage = ('<p class="intro">アメリカ動物病院協会（AAHA）の2019年のガイドラインは、犬の一生を「子犬・若い成犬・成熟した成犬・シニア」などに分け、<b>シニアは推定寿命の最後の25%から</b>としています。寿命は犬種や体の大きさで違うため、何歳からシニアかは一律に決めていません。</p>'
                     '<p class="intro">環境省のパンフレットも、7歳ごろを「シニアの年代になり栄養や健康管理により気を配るように」なる時期として紹介しています。</p>')
            seven = ('<p class="intro">「犬の1年は人間の7年」という言い方がありますが、環境省の表では、小型犬・中型犬の1歳は人間の15歳、大型犬の1歳は12歳で、はじめの1〜2年で一気に大人になります。'
                     'ラブラドール・レトリーバーの遺伝子の変化から年齢を比べた2020年の研究でも、単純な7倍ではなく、若いうちに早く進む曲線になると報告されています。</p>')
            qas = [("小型犬と中型犬で違いはありますか？", "もとにしている環境省の表は、小型犬と中型犬を同じ欄にまとめています。体の大きさで年のとり方は違うとされるので、表はあくまで目安です。"),
                   ("1歳未満の子犬は何歳くらいですか？", "環境省の表は1歳からです。1歳で人間の15歳（大型犬は12歳）ごろとされ、この1年で一気に大人の体になります。"),
                   ("保護犬で、年齢が分かりません。", "動物病院では、歯の状態や体つきなどから年齢を推定してもらえます。推定の年齢をメモしておき、毎年の健康診断の数字と一緒に残すと、変化が分かりやすくなります。"),
                   ("18歳以上は計算できますか？", "表は17歳までです。計算ツールでは、同じ増え方で延ばした目安を出しています。")]
            title = "犬の年齢 人間換算｜小型犬・中型犬・大型犬の早見表と計算ツール"
            desc = "犬の年齢を人間の年齢に換算する早見表と計算ツール。環境省の目安をもとに、小型犬・中型犬と大型犬に分けて1〜17歳を一覧にしました。「1年＝7年」は本当か、何歳からシニアか、年齢に合わせて残したい記録も。"
            h1, tag = "犬の年齢 人間換算", "小型犬・中型犬・大型犬の早見表と計算"
            srcs = [SRC_ENV_AGE, SRC_AAHA_DOG_LIFE, SRC_WANG]
        else:
            th = "<tr><th>猫の年齢</th><th>人間でいうと</th></tr>"
            trs = "\n".join("    <tr><th>%d歳</th><td>%d歳</td></tr>" % (n, s) for n, b, s in AGE_TABLE)
            rule = ('<ul class="karte">\n'
                    '  <li><div><b>1歳で15歳、2歳で24歳</b><p>はじめの2年で、一気に大人になります。</p></div></li>\n'
                    '  <li><div><b>そのあとは1年に4歳ずつ</b><p>3歳で28歳、10歳で56歳、15歳で76歳。表にない年齢も、この決まりで出せます。</p></div></li>\n'
                    '</ul>')
            stage = ('<p class="intro">アメリカ動物病院協会（AAHA）と全米猫獣医師協会（AAFP）の2021年のガイドラインは、猫の一生を年齢で4つに分けています。</p>'
                     '<div class="tablewrap"><table class="bcs wtab">\n'
                     '    <tr><th>段階</th><th>年齢</th></tr>\n'
                     '    <tr><th>子猫</th><td>0〜1歳</td></tr>\n'
                     '    <tr><th>若い成猫</th><td>1〜6歳</td></tr>\n'
                     '    <tr><th>成猫</th><td>7〜10歳</td></tr>\n'
                     '    <tr><th>シニア</th><td>10歳をこえてから</td></tr>\n'
                     '</table></div>'
                     '<p class="aside">同じガイドラインは、動物病院での健康診断を少なくとも年1回、シニアになったら半年に1回を目安にしています。シニアでも体の状態がよい猫は、成猫と同じに扱うこともあるとしています。</p>')
            seven = ""
            qas = [("1歳未満の子猫は何歳くらいですか？", "環境省の表は1歳からです。1歳で人間の15歳ごろとされ、この1年で一気に大人の体になります。"),
                   ("保護猫で、年齢が分かりません。", "動物病院では、歯の状態や体つきなどから年齢を推定してもらえます。推定の年齢をメモしておき、毎年の健康診断の数字と一緒に残すと、変化が分かりやすくなります。"),
                   ("外で暮らす猫は、年のとり方が違いますか？", "環境省の表には「品種や飼育環境等によって違ってきます」と注があります。表は目安として見てください。"),
                   ("18歳以上は計算できますか？", "表は17歳までです。計算ツールでは、同じ1年に4歳ずつの増え方で延ばした目安を出しています。")]
            title = "猫の年齢 人間換算｜早見表（1〜17歳）と計算ツール"
            desc = "猫の年齢を人間の年齢に換算する早見表と計算ツール。環境省の目安（1歳で15歳、2歳で24歳、以降1年に4歳）をもとに一覧にしました。子猫・成猫・シニアの区切り、健康診断の間隔、年齢に合わせて残したい記録も。"
            h1, tag = "猫の年齢 人間換算", "早見表と計算ツール"
            srcs = [SRC_ENV_AGE, SRC_AAHA_CAT_LIFE]
        faq_h, faq_ld = faq(qas)
        rec = [("体重（月1回）", "同じ体重計・同じ時間帯で。少しずつの減り方は、見た目より数字で気づきます。", "/%s/bcs/" % a, "体型の早見表"),
               ("飲んだ水の量", "急によく飲むようになったら、1日の量を測っておくと話が早く進みます。", "/%s/insuiryo/" % a, "飲水量の測り方と計算"),
               ("寝ているときの呼吸数", "落ち着いているときの回数を、ふだんの値として残しておきます。", "/%s/kokyusu/" % a, "呼吸数カウンター"),
               ("健康診断の数字", "腎臓・血糖などの検査の数字は、毎年並べると変化が見えます。", "/%s/" % a, "病気ごとの記録のまとめ")]
        rec_h = '<ul class="karte">\n' + "\n".join('  <li><div><b>%s</b><p>%s <a href="%s">%s</a></p></div></li>' % x for x in rec) + "\n</ul>"
        body = "\n".join([
            '<p class="intro">%sの年齢を、人間の年齢にするとどのくらいかをまとめました。<br>環境省のパンフレットにある目安をもとにした早見表と、年齢を入れるだけの計算ツールです。</p>' % pet,
            sec("計算する"), age_form(a),
            sec("%sの年齢 早見表（1〜17歳）" % an, "環境省「人間の年齢に換算した犬・猫の年齢の目安」より。品種や飼育環境で違ってきます。"),
            '<div class="tablewrap"><table class="bcs wtab">\n    %s\n%s\n</table></div>' % (th, trs),
            sec("計算のしかた"), rule,
            (sec("「犬の1年は人間の7年」は本当？") + seven) if seven else "",
            sec("何歳からシニア？"), stage,
            sec("年齢に合わせて残しておきたい記録"),
            '<p class="intro">年を重ねると、体の変化はゆっくり進みます。若いうちから同じやり方で数字を残しておくと、変わり始めに気づきやすくなります。</p>',
            rec_h,
            sec("よくある質問"), faq_h,
            sources_html(srcs),
            '<p class="disclaimer">このページの換算は、資料にある目安です。%sの健康状態や寿命を判断するものではありません。体調が気になるときは、かかりつけの獣医さんにご相談ください。</p>' % pet])
        ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "%sの年齢の人間換算" % an, "url": BASE + path,
              "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "inLanguage": "ja",
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}, "publisher": ORG}
        write_page(path, title, desc, h1, tag, body, crumbs=[(an, "/%s/" % a), ("年齢の人間換算", path)], color="brand",
                   extra_ld=[faq_ld, ld], scripts=NENREI_JS, article=True)


# ---------- 1日に必要なカロリーの計算（犬・猫） ----------
SRC_AAHA_NUT = ("AAHA「2021 Nutrition and Weight Management Guidelines for Dogs and Cats」Box 1 Energy Requirement Calculations",
                "https://www.aaha.org/wp-content/uploads/globalassets/02-guidelines/2021-nutrition-and-weight-management/resourcepdfs/nutritiongl_box1.pdf",
                "RER＝体重(kg)の0.75乗×70、ライフステージ係数")

# (表示名, 係数の下限, 上限)
CAL_FACTORS = {
    "neko": [("避妊・去勢した成猫", 1.2, 1.4), ("避妊・去勢していない成猫", 1.4, 1.6), ("あまり動かない・太りやすい成猫", 1.0, 1.0),
             ("成長期の子猫", 2.5, 2.5)],
    "inu": [("避妊・去勢した成犬", 1.4, 1.6), ("避妊・去勢していない成犬", 1.6, 1.8), ("あまり動かない・太りやすい成犬", 1.0, 1.2),
            ("子犬（生後4か月未満）", 3.0, 3.0), ("子犬（生後4か月から大人になるまで）", 2.0, 2.0)],
}

CAL_JS = """<script>
(function(){
  var f=document.getElementById('kcalc'), out=document.getElementById('kout');
  function num(id){var x=parseFloat(String(document.getElementById(id).value).replace(',','.')); return isNaN(x)?null:x;}
  f.addEventListener('submit',function(e){e.preventDefault();
    var w=num('kw'), fd=num('kfood'), o=document.getElementById('kstage').selectedOptions[0];
    if(!w||w<=0||w>100){out.textContent='体重（kg）を入れてください。';out.hidden=false;return;}
    var lo=parseFloat(o.getAttribute('data-lo')), hi=parseFloat(o.getAttribute('data-hi'));
    var rer=70*Math.pow(w,0.75), a=Math.round(rer*lo), b=Math.round(rer*hi);
    var kc=a===b?(a+' kcal'):(a+'〜'+b+' kcal');
    var h='1日に必要なカロリーの目安は <strong>'+kc+'</strong> です。<br><small>安静時のエネルギー（RER）'+Math.round(rer)+' kcal × 係数 '+(lo===hi?lo:lo+'〜'+hi)+'</small>';
    if(fd&&fd>0){var ga=Math.round(a/fd*100), gb=Math.round(b/fd*100); h+='<br>このフード（100gあたり'+fd+' kcal）なら、1日 <strong>'+(ga===gb?ga:ga+'〜'+gb)+' g</strong> ほどです。<small>（おやつの分は含みません）</small>';}
    out.innerHTML=h; out.hidden=false;
    if(window.gtag)gtag('event','tool_use',{tool:'calorie'});});
})();
</script>"""


def build_calorie():
    for a in ("neko", "inu"):
        an, pet = ANIMAL[a], PET[a]
        path = "/%s/calorie/" % a
        facs = CAL_FACTORS[a]
        opts = "".join('<option data-lo="%s" data-hi="%s">%s</option>' % (lo, hi, n) for n, lo, hi in facs)
        form = ('<form id="kcalc" class="calc">'
                '<label>体重<span><input id="kw" class="short" inputmode="decimal" autocomplete="off"> kg</span></label>'
                '<label>今の様子<span><select id="kstage">%s</select></span></label>'
                '<label>フードのカロリー（なくても計算できます）<span>100gあたり <input id="kfood" class="short" inputmode="decimal" autocomplete="off"> kcal</span></label>'
                '<button class="btn" type="submit">1日のカロリーを計算する</button>'
                '<p id="kout" class="calc-out" role="status" hidden></p>'
                '<p class="aside">入れた数字はこのページから送られず、保存もされません。</p></form>') % opts
        weights = [2.5, 3, 3.5, 4, 4.5, 5, 6, 7] if a == "neko" else [2, 3, 5, 7, 10, 15, 20, 30]
        n0, lo0, hi0 = facs[0]
        trs = "\n".join("    <tr><th>%skg</th><td>%d kcal</td><td>%d〜%d kcal</td></tr>"
                        % (("%g" % w), round(70 * w ** 0.75), round(70 * w ** 0.75 * lo0), round(70 * w ** 0.75 * hi0)) for w in weights)
        fac_rows = "\n".join("    <tr><th>%s</th><td>%s</td></tr>" % (n, ("%g" % lo) if lo == hi else "%g〜%g" % (lo, hi)) for n, lo, hi in facs)
        qas = [("計算した量を、そのまま与えればいいですか？", "計算はスタートの目安です。AAHAのガイドラインも、体重と体型（BCS）を見ながら量を調整するとしています。2〜4週間ごとに体重を量って、増えたり減ったりしていれば少しずつ見直します。"),
               ("室内飼いで、あまり動きません。", "ガイドラインには「室内で動きの少ない子は、表より少ないカロリーでよいことがある」と注があります。「あまり動かない・太りやすい」を選ぶか、体重の変化を見ながら調整してください。"),
               ("持病があって、療法食を食べています。", "療法食や持病がある子は、病院で指示された量が優先です。このページの計算は、健康な子の目安です。"),
               ("ダイエット中のカロリーも計算できますか？", "減量中の量は、目標体重の決め方も含めて病院で相談するのがおすすめです。このページでは、減量用の係数は使っていません。"),
               ("おやつはどのくらいまで？", "おやつのカロリーも1日の合計に入ります。おやつを多くあげた日は、その分をメモしておくと、体重が変わったときに原因を考えやすくなります。")]
        faq_h, faq_ld = faq(qas)
        body = "\n".join([
            '<p class="intro">%sが1日に必要なカロリーの目安を、体重から計算します。<br>アメリカ動物病院協会（AAHA）のガイドラインの計算式をもとにしています。フードのカロリーを入れると、1日のグラム数も出ます。</p>' % pet,
            sec("計算する"), form,
            sec("計算のしかた"),
            steps_html(["安静時に必要なエネルギー（RER）を出します。<b>RER ＝ 体重(kg)の0.75乗 × 70</b>",
                        "今の様子に合わせた係数をかけます。<b>1日に必要なカロリー ＝ RER × 係数</b>",
                        "フードの袋にある「100gあたりのカロリー」で割ると、1日のグラム数になります。"]),
            sec("係数の一覧（AAHA）"),
            '<div class="tablewrap"><table class="bcs wtab">\n    <tr><th>今の様子</th><th>係数</th></tr>\n%s\n</table></div>' % fac_rows,
            '<p class="aside">妊娠中・授乳中、減量中の係数は、このページでは扱っていません。</p>',
            sec("体重ごとの早見表", "%s の場合です。" % n0),
            '<div class="tablewrap"><table class="bcs wtab">\n    <tr><th>体重</th><th>RER</th><th>1日の目安</th></tr>\n%s\n</table></div>' % trs,
            sec("量を決めたら、体重で確かめる"),
            '<p class="intro">計算はあくまでスタートです。同じ体重計で月に1〜2回量り、体型の早見表（BCS）とあわせて見ると、今の量が合っているかが分かります。</p>',
            '<ul class="karte">\n'
            '  <li><div><b>体重</b><p>同じ体重計・同じ時間帯で。<a href="/%s/bcs/">体型の早見表（BCS）</a>も一緒に。</p></div></li>\n'
            '  <li><div><b>食べた量</b><p>フードをはかりで量ると、日ごとのばらつきが分かります。</p></div></li>\n'
            '  <li><div><b>おやつ・トッピング</b><p>1日の合計に入るので、あげた日はメモを。</p></div></li>\n'
            '</ul>' % a,
            '<p class="aside">体重や食べた量は、<a href="/%s/">病気ごとの記録のまとめ</a>にある記録表やアプリにも残せます。</p>' % a,
            sec("よくある質問"), faq_h,
            sources_html([SRC_AAHA_NUT]),
            '<p class="disclaimer">このページの計算は、健康な%sのカロリーの目安です。持病がある・療法食を食べている・減量中の子は、病院の指示を優先してください。ごはんの量や内容の判断はしません。</p>' % pet])
        ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "%sのカロリー計算" % an, "url": BASE + path,
              "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "inLanguage": "ja",
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}, "publisher": ORG}
        write_page(path, "%sのカロリー計算｜1日に必要なカロリーとフードの量（体重別の早見表つき）" % an,
                   "%sが1日に必要なカロリーを体重から計算するツール。AAHA（アメリカ動物病院協会）の計算式（RER×係数）をもとに、避妊・去勢の有無や%sの時期に合わせて出します。フードのカロリーを入れると1日のグラム数も。体重別の早見表つき。" % (an, "子猫" if a == "neko" else "子犬"),
                   "%sのカロリー計算" % an, "1日に必要なカロリーと、フードの量", body,
                   crumbs=[(an, "/%s/" % a), ("カロリー計算", path)], color="brand", extra_ld=[faq_ld, ld], scripts=CAL_JS, article=True)


# ---------- 子ども: 離乳食の食材チェック表・卵の進め方 ----------
SRC_CFA_GUIDE = ("こども家庭庁「授乳・離乳の支援ガイド」（2019年改定版）",
                 "https://www.cfa.go.jp/policies/boshihoken/junyuu", "開始の時期、1さじずつ、卵黄から全卵へ、離乳の進め方の目安（p.30〜34）")
SRC_CFA_START = ("こども家庭庁「離乳スタートガイド」",
                 "https://www.cfa.go.jp/assets/contents/node/basic_page/field_ref_resources/6790a829-15c7-49d3-9156-9e40e8d9c20c/20921f30/20230401_policies_boshihoken_junyuu_05.pdf",
                 "卵はしっかり加熱したものを卵黄から、少量で様子をみながら")
SRC_CAA_ALLERGY = ("消費者庁「アレルギー表示について（令和8年4月時点）」",
                   "https://www.caa.go.jp/policies/policy/food_labeling/food_sanitation/allergy/assets/food_labeling_cms204_260401_01.pdf",
                   "表示義務9品目・表示推奨20品目（2026年4月1日改正）")
SRC_JSPACI_EGG = ("日本小児アレルギー学会「鶏卵アレルギー発症予防に関する提言」（2017年）",
                  "https://www.jspaci.jp/uploads/2017/06/teigen20170616.pdf", "湿疹のある赤ちゃんは、医師の管理のもとで")
SRC_ALLERGY_PORTAL = ("アレルギーポータル（日本アレルギー学会）「食物アレルギー」", "https://allergyportal.jp/knowledge/food/",
                      "医師の指示なしに、原因と疑われる食べ物を自宅で試さない")

ALLERGY_MUST = ["えび", "カシューナッツ", "かに", "くるみ", "小麦", "そば", "卵", "乳", "落花生（ピーナッツ）"]
ALLERGY_REC = ["アーモンド", "あわび", "いか", "いくら", "オレンジ", "キウイフルーツ", "牛肉", "ごま", "さけ", "さば", "大豆",
               "鶏肉", "バナナ", "ピスタチオ", "豚肉", "マカダミアナッツ", "もも", "やまいも", "りんご", "ゼラチン"]
FIRST_FOODS = [
    ("穀類", ["おかゆ（米）", "うどん", "食パン", "そうめん", "オートミール"]),
    ("野菜・いも", ["にんじん", "かぼちゃ", "じゃがいも", "さつまいも", "だいこん", "かぶ", "キャベツ", "ほうれんそう", "こまつな", "トマト", "ブロッコリー", "たまねぎ"]),
    ("果物", ["りんご", "バナナ", "みかん", "いちご"]),
    ("たんぱく質", ["豆腐", "しらす", "たい・ひらめ（白身魚）", "固ゆでの卵黄", "全卵", "鶏ささみ", "鮭", "納豆", "きな粉", "ヨーグルト（無糖）", "牛乳（加熱して料理に）", "チーズ"]),
]


def food_sheet(groups, cols, cls=""):
    th = "".join("<th>%s</th>" % c for c in ["食材"] + cols)
    rows = []
    for g, items in groups:
        rows.append('      <tr class="g"><td colspan="%d">%s</td></tr>' % (len(cols) + 1, g))
        rows += ['      <tr><td class="f">%s</td>%s</tr>' % (x, "<td></td>" * len(cols)) for x in items]
    return "\n".join(['<div class="sheet%s">' % cls, '  <div class="top">名前 <span>&nbsp;</span></div>',
                      "  <table>", "      <tr>%s</tr>" % th, "\n".join(rows), "  </table>", "</div>"])


def build_rinyushoku():
    col = "allergy"
    # 1) 食材チェック表
    path = "/kodomo/rinyushoku/check/"
    cols = ["はじめての日", "量", "様子・気になったこと"]
    s1 = food_sheet(FIRST_FOODS, cols)
    s2 = food_sheet([("表示義務（9品目）", ALLERGY_MUST), ("表示推奨（20品目）", ALLERGY_REC)], cols, " sheet2")
    qas = [("どの順番で進めればいいですか？", "「授乳・離乳の支援ガイド」では、おかゆから始め、慣れたらじゃがいもや野菜・果物、さらに慣れたら豆腐・白身魚・固ゆでした卵黄へと、種類を増やしていく流れが紹介されています。チェック表の並びも、この流れに近い順にしています。"),
           ("新しい食材は、1日にいくつまで？", "ガイドでは、新しい食品は離乳食用のスプーンで1さじずつ与えて、様子をみながら量を増やすとしています。1回に1つずつにすると、何が合わなかったのかが分かりやすくなります。"),
           ("アレルギーが心配なので、卵や小麦は遅らせたほうがいいですか？", "ガイドには、離乳の開始や特定の食べ物を始める時期を遅らせても、食物アレルギーの予防になるという科学的な根拠はないと書かれています。湿疹がある・すでに診断を受けているお子さんは、主治医の先生と相談しながら進めてください。"),
           ("表示推奨の20品目も、全部食べさせたほうがいいですか？", "表示推奨の一覧は、加工食品のラベルにどの食材が書かれるかの決まりです。食べさせる順番や、全部を試す必要があるという意味ではありません。家庭の食事に出てくるものから、チェックに使ってください。"),
           ("食べたあと、気になる様子があったら？", "自己判断で続けたり量を増やしたりせず、受診してください。食べた時刻・量・出た症状と時刻・写真があると、伝えやすくなります。")]
    faq_h, faq_ld = faq(qas)
    body = "\n".join([
        '<p class="intro noprint">離乳食で、はじめて食べた食材と日付・量・様子をチェックする表です。A4で2枚。1枚目はよく使う食材、2枚目は加工食品のアレルギー表示の対象になっている29品目（2026年4月の改正後）です。</p>',
        '<div class="printbar noprint"><button class="btn" type="button" onclick="window.print()">チェック表を印刷する（A4・2枚）</button></div>',
        s1, s2,
        '<div class="noprint">',
        sec("使い方"),
        steps_html(["はじめての食材は、1さじから。食べた日と量を書きます。",
                    "食べたあとの様子（口のまわり・皮ふ・きげん・便など）で気づいたことを、そのまま書きます。何もなければ「なし」で十分です。",
                    "受診のときは、この表を持っていくと、何をいつ食べたかがすぐ伝わります。"]),
        sec("アレルギー表示の29品目（2026年4月から）"),
        '<p class="intro">消費者庁の決まりで、加工食品のラベルに必ず書かれるのが<b>表示義務の9品目</b>、できるだけ書くようすすめられているのが<b>表示推奨の20品目</b>です。2026年4月1日の改正で、カシューナッツが表示義務に、ピスタチオが表示推奨に加わりました（それまでに作られた商品などのための、2年間の経過措置があります）。</p>',
        '<ul class="karte">\n  <li><div><b>表示義務（9品目）</b><p>%s</p></div></li>\n  <li><div><b>表示推奨（20品目）</b><p>%s</p></div></li>\n</ul>' % ("、".join(ALLERGY_MUST), "、".join(ALLERGY_REC)),
        sec("はじめての食材を試すときの、ちょっとしたコツ"),
        '<ul class="karte">\n'
        '  <li><div><b>1回に1つ</b><p>新しい食材を同じ日にいくつも試さないと、様子が変わったときに原因を考えやすくなります。</p></div></li>\n'
        '  <li><div><b>受診できる時間帯に</b><p>何かあってもすぐ病院にかかれる、平日の日中に試すと安心です。</p></div></li>\n'
        '  <li><div><b>気になったら写真</b><p>口のまわりや皮ふの赤みは、時間がたつと消えることがあります。写真と時刻を残しておくと伝えやすくなります。</p></div></li>\n'
        '</ul>',
        sec("スマートフォンで残すなら"),
        appcard('はじめて食べたものの記録や、症状・負荷試験の経過は、<a href="/arekko/">アレルギーっ子ノート</a>でも残せます。'),
        sec("よくある質問"), faq_h,
        sources_html([SRC_CFA_GUIDE, SRC_CAA_ALLERGY, SRC_ALLERGY_PORTAL]),
        '<p class="disclaimer">このチェック表は、食べたものを記録するための道具です。食べさせる時期・量・順番の判断はしません。湿疹がある・食物アレルギーと診断されている・心配な症状がある場合は、主治医の先生の指示に従ってください。</p>',
        "</div>"])
    write_page(path, "離乳食 食材チェック表（印刷用PDF）｜はじめて食べた食材とアレルギー表示29品目",
               "離乳食ではじめて食べた食材の日付・量・様子をチェックする、印刷用の表（A4・2枚）。よく使う食材と、2026年4月改正後のアレルギー表示29品目（義務9・推奨20、カシューナッツ・ピスタチオを含む）の一覧つき。無料・登録なし。",
               "離乳食の食材チェック表", "はじめて食べた日・量・様子を、A4の表に", body,
               crumbs=[("子ども", "/kodomo/"), ("離乳食の食材チェック表", path)], color=col, extra_ld=[faq_ld], article=True,
               related=[("離乳食の卵の進め方", "/kodomo/rinyushoku/tamago/", "卵黄から全卵へ。ガイドの目安量と記録表"),
                        ("子どもの食物アレルギーと、おうちの記録", "/kodomo/allergy/", "食べたもの・症状・負荷試験の経過")])

    # 2) 卵の進め方
    path = "/kodomo/rinyushoku/tamago/"
    rec_cols = ["日付", "時刻", "卵の形", "量", "様子・気になったこと"]
    trs = "\n".join('      <tr><td class="d">%d</td>%s</tr>' % (i, "<td></td>" * len(rec_cols)) for i in range(1, 25))
    rec = "\n".join(['<div class="sheet">', '  <div class="top">名前 <span>&nbsp;</span></div>', "  <table>",
                     "      <tr><th>回</th>%s</tr>" % "".join("<th>%s</th>" % c for c in rec_cols), trs, "  </table>",
                     '  <p class="legend">卵の形の例: 固ゆでの卵黄／固ゆでの卵白／全卵（固ゆで・炒り卵など）／卵を使った加工品</p>', "</div>"])
    stage = ('<div class="tablewrap"><table class="bcs wtab">\n'
             '    <tr><th>時期</th><th>1回あたりの目安</th></tr>\n'
             '    <tr><th>離乳初期<br><small>生後5〜6か月ごろ</small></th><td>つぶした豆腐・白身魚・<b>卵黄</b>などを試してみる（量の数字はなし）</td></tr>\n'
             '    <tr><th>離乳中期<br><small>7〜8か月ごろ</small></th><td><b>卵黄1〜全卵1/3</b></td></tr>\n'
             '    <tr><th>離乳後期<br><small>9〜11か月ごろ</small></th><td><b>全卵1/2</b></td></tr>\n'
             '    <tr><th>離乳完了期<br><small>12〜18か月ごろ</small></th><td><b>全卵1/2〜2/3</b></td></tr>\n'
             '</table></div>'
             '<p class="aside">「授乳・離乳の支援ガイド」の「離乳の進め方の目安」より。たんぱく質は、卵・魚・肉・豆腐・乳製品のうち1つを使う場合の量で、ガイドは「あくまでも目安であり、子どもの食欲や成長・発達の状況に応じて調整する」としています。</p>')
    qas = [("卵黄は、どのくらい加熱すればいいですか？", "こども家庭庁の「離乳スタートガイド」は、卵はしっかり加熱したものを卵黄から始める、としています。ガイド本文にも「固ゆでした卵黄」とあります。"),
           ("いつ卵白に進めばいいですか？", "ガイドの目安表では、離乳中期（7〜8か月ごろ）の量が「卵黄1〜全卵1/3」となっていて、卵黄から全卵へ進む流れが示されています。進め方に迷うときや、湿疹があるお子さんは、主治医の先生に相談してください。"),
           ("湿疹があるのですが、卵を始めていいですか？", "日本小児アレルギー学会の提言は、湿疹（アトピー性皮膚炎）のある赤ちゃんについて、医師の管理のもとで卵を始めることをすすめています。自己判断で始める前に、主治医の先生に相談してください。"),
           ("卵アレルギーと言われています。この表で進めていいですか？", "すでに診断されている・疑われている場合は、このページの目安ではなく、主治医の先生の指示に従ってください。自宅で食べる量を決めるときも、先生の指示が基本です。記録表は、その経過を残すのに使えます。"),
           ("食べたあと、口のまわりが赤くなりました。", "それ以上食べさせず、様子を見ながら受診を考えてください。息苦しそう・ぐったりしている・くり返し吐くなどのときは、すぐに救急を受診してください。時刻と写真を残しておくと伝えやすくなります。")]
    faq_h, faq_ld = faq(qas)
    body = "\n".join([
        '<p class="intro noprint">離乳食の卵は、<b>しっかり加熱した卵黄から始めて、全卵へ</b>進めるのが、国のガイドで示されている流れです。<br>「授乳・離乳の支援ガイド」の目安量と、試した日・量・様子を書ける記録表（A4）をまとめました。</p>',
        '<div class="noprint">',
        sec("国のガイドにある、卵の進め方"),
        steps_html(["離乳食に慣れて、おかゆ・野菜・豆腐や白身魚などを食べられるようになったら、<b>固ゆでした卵黄</b>を少量から。",
                    "様子をみながら、少しずつ量を増やします。",
                    "卵黄に慣れたら、<b>全卵</b>へ進めます（ガイドの表では、離乳中期に「卵黄1〜全卵1/3」）。"]),
        sec("時期ごとの目安量（1回あたり）"), stage,
        sec("アレルギーが心配なとき"),
        '<p class="intro">ガイドには、卵などを始める時期を遅らせても、食物アレルギーの予防になるという科学的な根拠はない、と書かれています。一方で、<b>湿疹がある赤ちゃんや、すでに食物アレルギーと診断されている・疑われている場合は、主治医の先生の指示のもとで進める</b>ことが大切です。日本小児アレルギー学会の提言も、湿疹のある赤ちゃんの卵は医師の管理のもとで、としています。</p>',
        "</div>",
        sec("卵の記録表（印刷用）"),
        '<div class="printbar noprint"><button class="btn" type="button" onclick="window.print()">卵の記録表を印刷する（A4）</button></div>',
        rec,
        '<div class="noprint">',
        sec("記録のコツ"),
        '<ul class="karte">\n'
        '  <li><div><b>卵の形と量を具体的に</b><p>「固ゆで卵黄 小さじ1/2」「卵白 1さじ」など、形と量をそのまま書きます。</p></div></li>\n'
        '  <li><div><b>時刻</b><p>食べた時刻と、気になる様子が出た時刻を書くと、受診のときに伝わりやすくなります。</p></div></li>\n'
        '  <li><div><b>受診できる時間帯に</b><p>新しい形や量を試すのは、すぐ病院にかかれる平日の日中が安心です。</p></div></li>\n'
        '</ul>',
        sec("スマートフォンで残すなら"),
        appcard('卵を含む食べたものや、症状・負荷試験と自宅での摂取の経過は、<a href="/arekko/">アレルギーっ子ノート</a>でも残せます。'),
        sec("よくある質問"), faq_h,
        sources_html([SRC_CFA_GUIDE, SRC_CFA_START, SRC_JSPACI_EGG, SRC_ALLERGY_PORTAL]),
        '<p class="disclaimer">このページは、国のガイドにある目安と、記録表の紹介です。食べさせる時期や量の判断はしません。湿疹がある・食物アレルギーと診断されている・心配な症状がある場合は、主治医の先生の指示に従ってください。</p>',
        "</div>"])
    write_page(path, "離乳食の卵の進め方｜卵黄から全卵へのスケジュール（目安量）と記録表",
               "離乳食の卵は、しっかり加熱した卵黄から始めて全卵へ。こども家庭庁「授乳・離乳の支援ガイド」の時期ごとの目安量（中期 卵黄1〜全卵1/3、後期 全卵1/2、完了期 全卵1/2〜2/3）と、試した日・量・様子を書ける印刷用の記録表（A4）。",
               "離乳食の卵の進め方", "卵黄から全卵へ。ガイドの目安量と記録表", body,
               crumbs=[("子ども", "/kodomo/"), ("離乳食の卵の進め方", path)], color=col, extra_ld=[faq_ld], article=True,
               related=[("離乳食の食材チェック表", "/kodomo/rinyushoku/check/", "はじめて食べた日・量・様子。アレルギー表示29品目つき"),
                        ("子どもの食物アレルギーと、おうちの記録", "/kodomo/allergy/", "食べたもの・症状・負荷試験の経過")])


# ---------- 子ども: 離乳食 食材別「はじめての◯◯」 ----------
SRC_CAA_NUTS = ("消費者庁「硬い豆やナッツ類は5歳以下の子どもには食べさせないで！」（子ども安全メール Vol.580）",
                "https://www.caa.go.jp/policies/policy/consumer_safety/child/project_001/mail/20220128/",
                "硬い豆やナッツ類は5歳以下の子どもに食べさせない")
SRC_CAA_ROUND = ("消費者庁「ミニトマトや大粒のブドウは4等分しましょう！」（子ども安全メール Vol.549）",
                 "https://www.caa.go.jp/policies/policy/consumer_safety/child/project_001/mail/20210408/",
                 "球状の食品は丸ごと食べさせず、4等分する・調理して軟らかくする")
SRC_MAFF_HIJIKI = ("農林水産省「ヒジキに含まれるヒ素の低減に向けた取組」",
                   "https://www.maff.go.jp/j/syouan/nouan/kome/k_as/maff_hijiki.html",
                   "乾燥ヒジキの無機ヒ素は、水戻しで5割程度、ゆでこぼしで9割程度減る")
SRC_CFA_JIKO = ("「教育・保育施設等における事故防止及び事故発生時の対応のためのガイドライン」施設・事業者向け（こども家庭庁掲載）",
                "https://www.cfa.go.jp/assets/contents/node/basic_page/field_ref_resources/03f45df9-97e1-4016-b0c3-8496712699a3/39b6fd36/20230607_policies_child-safety_effort_guideline_02.pdf",
                "りんごは、離乳の完了期までは加熱して提供する")
SRC_GOEN = ("「教育・保育施設等で発生した主な誤嚥（窒息）事故と食材の特徴」（令和8年11月、文京区掲載）", "https://www.city.bunkyo.lg.jp/documents/13907/goenntosyokuzi.pdf",
            "りんごの事故の例、離乳期はやわらかくなるまで加熱")
SRC_ANISAKIS = ("厚生労働省「アニサキスによる食中毒を予防しましょう！」", "https://www.mhlw.go.jp/stf/web_magazine/closeup/44.html", "寄生する魚、死滅する加熱と冷凍の条件")
SRC_FSC_ANISAKIS = ("食品安全委員会「アニサキス リスクプロファイル」（2025年3月）", "https://www.fsc.go.jp/risk_profile/index.data/250307AnisakisRiskprofile.pdf", "タラも原因の魚として報告されていること")
SRC_NIPPON_SAKE = ("nippon.com「サケ：朝ごはんからすしまで、和食の万能選手」", "https://www.nippon.com/ja/articles/-/57872", "身は赤いが、白身魚に分類されること")
SRC_HONEY = ("厚生労働省「ハチミツを与えるのは1歳を過ぎてから。」", "https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000161461.html", "乳児ボツリヌス症の予防")
SRC_SAPPORO_KAYU = ("札幌市豊平区「離乳初期 離乳食作り基本テクニック」", "https://www.city.sapporo.jp/toyohira/s249/159557.html", "10倍がゆの米と水の割合")
SRC_SAITAMA_KAYU = ("さいたま市 離乳食の資料", "https://www.city.saitama.lg.jp/003/001/005/p087964_d/fil/3_rinyuusyoku-youjisyoku.pdf", "ごはんから作る方法、小分けの冷凍")
G_SHIROMI = "ガイドには、おかゆや野菜、果物に慣れ、「さらに慣れたら豆腐や白身魚、固ゆでした卵黄など」と種類を増やしていく、と書かれています。%s"
ANISAKIS_TIP = "アニサキスという寄生虫がいることがあります。厚生労働省は、70℃以上、または60℃なら1分の加熱で死滅するとしています。離乳食では、中まで完全に火を通します。"
G_VEG = "ガイドには、おかゆに慣れてきたら「じゃがいもや人参等の野菜、果物」と種類を増やしていく、と書かれています。%sの個別の時期は書かれていません。"
ROUND_TIP = "消費者庁は、ミニトマトやブドウなど球状の食品を丸ごと食べさせると窒息するリスクがあるとして、乳幼児には4等分する、調理して軟らかくするよう呼びかけています。"
RED_TIP = "果汁がついて、口のまわりが赤くなることもあります。気になったら時刻と写真を残しておくと、受診のときに伝えやすくなります。"
GUIDE_FLOW = "離乳の開始は、おかゆ（米）から。慣れてきたら野菜・果物、さらに慣れたら豆腐や白身魚、固ゆでした卵黄へ"
# 「離乳の進め方の目安」（ガイド p.34）の1回あたりの量: (中期, 後期, 完了期)
GUIDE_AMT = {
    "grain": ("穀類", "全がゆ50〜80g", "全がゆ90g〜軟飯80g", "軟飯90g〜ご飯80g"),
    "veg": ("野菜・果物", "20〜30g", "30〜40g", "40〜50g"),
    "fish": ("魚", "10〜15g", "15g", "15〜20g"),
    "meat": ("肉", "10〜15g", "15g", "15〜20g"),
    "tofu": ("豆腐", "30〜40g", "45g", "50〜55g"),
    "egg": ("卵", "卵黄1〜全卵1/3", "全卵1/2", "全卵1/2〜2/3"),
    "milk": ("乳製品", "50〜70g", "80g", "100g"),
}
FORMS = [("離乳初期（5〜6か月ごろ）", "なめらかにすりつぶした状態"), ("離乳中期（7〜8か月ごろ）", "舌でつぶせる固さ"),
         ("離乳後期（9〜11か月ごろ）", "歯ぐきでつぶせる固さ"), ("離乳完了期（12〜18か月ごろ）", "歯ぐきで噛める固さ")]
G_PROGRESS = "ガイドには「離乳が進むにつれ」の段落で、"
# slug, 名前, 見出し用の名前, 仲間, ガイドに書かれていること(HTML), 量の区分, 表示(義務/推奨/None, 表示の品目名), 気をつけたいこと[(見出し, 文)], 追加のQ&A
FOODS = [
    ("yogurt", "ヨーグルト", "ヨーグルト", "乳製品",
     G_PROGRESS + "「ヨーグルト、塩分や脂肪の少ないチーズも用いてよい」と書かれています。初期の食材としての記載はなく、離乳食に慣れてきてから使う食材として紹介されています。",
     "milk", ("義務", "乳"),
     [("砂糖の入っていないものを", "加糖のヨーグルトやデザート用のものは、砂糖が多く入っています。原材料の表示を見て、無糖（プレーン）を選ぶと量を合わせやすくなります。"),
      ("冷たすぎないように", "冷蔵庫から出してすぐのものは冷たいので、少し置いてからにすると食べやすくなります。")],
     [("ヨーグルトと牛乳は、どちらを先に？", "ガイドには順番の決まりはありません。牛乳を飲みものとして与えるのは1歳を過ぎてからが望ましい、とされています。乳製品が初めての場合は、ほかの新しい食材と同じ日に重ねないと、様子が変わったときに分かりやすくなります。")]),
    ("gyunyu", "牛乳", "牛乳", "乳製品",
     "ガイドには「牛乳を飲用として与える場合は、鉄欠乏性貧血の予防の観点から、1歳を過ぎてからが望ましい」と書かれています。料理に使う場合の開始時期は、ガイドには個別に書かれていません。",
     "milk", ("義務", "乳"),
     [("飲みものとしては1歳を過ぎてから", "ガイドの理由は、鉄が足りなくなる貧血の予防です。コップで飲ませるのは1歳を過ぎてからにします。"),
      ("料理に使うときは加熱して", "パンがゆやシチューなどに使う場合は、加熱してから。はじめて使う日は、ほかの新しい食材と重ねないようにします。")],
     [("育児用ミルクの代わりに牛乳を飲ませてもいいですか？", "ガイドは、牛乳を飲みものとして与えるのは1歳を過ぎてからが望ましいとしています。1歳前は母乳や育児用ミルクが基本です。")]),
    ("cheese", "チーズ", "チーズ", "乳製品",
     G_PROGRESS + "「ヨーグルト、塩分や脂肪の少ないチーズも用いてよい」と書かれています。チーズは種類によって塩分や脂肪が大きく違うので、ガイドでも「塩分や脂肪の少ない」とわざわざ書かれています。",
     "milk", ("義務", "乳"),
     [("塩分の少ないものを", "プロセスチーズは塩分が多めです。カッテージチーズのように塩分が少ないものや、使う量を少なくする工夫を。栄養成分表示の「食塩相当量」を見比べると分かります。"),
      ("のどに詰まらないように", "固いチーズやかたまりのままは、のどに詰まることがあります。細かくする・溶かすなど、時期の固さに合わせます。")],
     [("粉チーズは使えますか？", "粉チーズは塩分が多めの種類です。使う場合は、ひとつまみほどで風味づけにとどめる家庭もあります。")]),
    ("udon", "うどん", "うどん", "穀類",
     "ガイドには、離乳の開始は「おかゆ（米）から始める」と書かれています。うどんは穀類（主食）の仲間ですが、始める時期はガイドには個別に書かれていません。原料の小麦は、加工食品の表示が義務になっている品目です。",
     "grain", ("義務", "小麦"),
     [("塩分を確かめる", "うどんは作るときに塩を使うことが多い食品です。栄養成分表示の「食塩相当量」を確かめ、ゆでてから使うと塩分を減らせます。"),
      ("短く、やわらかく", "時期の固さに合わせてやわらかくゆで、短く切ったり、すりつぶしたりします。"),
      ("小麦がはじめての日", "小麦を使った食品がはじめての日は、ほかの新しい食材と重ねないようにすると、様子が変わったときに分かりやすくなります。")],
     [("うどんとパン、小麦はどちらから？", "ガイドに順番の決まりはありません。パンは小麦のほかに乳や卵、塩が入っていることがあるので、原材料の少ないうどんから始める家庭もあります。")]),
    ("pan", "パン（小麦）", "パン", "穀類",
     "ガイドには、離乳の開始は「おかゆ（米）から始める」と書かれています。パンは穀類（主食）の仲間ですが、始める時期はガイドには個別に書かれていません。原料の小麦は、加工食品の表示が義務になっている品目です。",
     "grain", ("義務", "小麦"),
     [("原材料の表示を見る", "食パンには、小麦のほかに乳・卵・バターなどが入っていることがあります。はじめての食材がいくつも重ならないよう、原材料の表示を確かめます。"),
      ("塩分と油脂", "パンには塩や油脂も入っています。パンがゆにするなど、時期の固さに合わせて使います。")],
     [("パンがゆは、牛乳で作ってもいいですか？", "料理に使う牛乳は加熱すれば使えますが、牛乳もはじめての場合は、パンとは別の日に試すと、どちらが合わなかったのかが分かりやすくなります。")]),
    ("ofu", "お麩", "お麩", "穀類",
     "お麩は、小麦のたんぱく質（グルテン）を固めた食品です。ガイドには個別に書かれていません。原料の小麦は、加工食品の表示が義務になっている品目です。",
     None, ("義務", "小麦"),
     [("小麦のたんぱく質が多い", "お麩は小麦のたんぱく質をまとめた食品です。うどんやパンなど、ほかの小麦の食品に慣れてから使う家庭もあります。"),
      ("もどして細かく", "水やだしでもどして、時期の固さに合わせて細かくします。乾いたままの粉を使う場合は、むせないように汁物に混ぜます。")],
     []),
    ("banana", "バナナ", "バナナ", "果物",
     "ガイドには、おかゆに慣れてきたら「じゃがいもや人参等の野菜、果物」と種類を増やしていく、と書かれています。バナナは加工食品の表示が推奨されている品目のひとつです。",
     "veg", ("推奨", "バナナ"),
     [("つぶしやすい", "熟したバナナは、すりつぶしやすい果物です。初期はなめらかにつぶし、時期に合わせて形を残していきます。"),
      ("加熱するかどうか", "ガイドに決まりはありません。はじめての日は加熱してから試す家庭もあります。")],
     [("1本の何分の1くらい？", "ガイドの量は「野菜・果物」の合計で、中期20〜30g、後期30〜40gです（1回あたり）。バナナ1本の中身はおよそ100gなので、目安は量ってみると分かりやすくなります。")]),
    ("mikan", "みかん", "みかん", "果物",
     "ガイドには、おかゆに慣れてきたら「野菜、果物」と種類を増やしていく、と書かれています。みかんの個別の時期は書かれていません。加工食品のアレルギー表示の品目にあるのは「オレンジ」です。",
     "veg", (None, "オレンジ"),
     [("薄皮と種", "薄皮や種は、のどに詰まったり飲み込みにくかったりします。初期は果汁や薄皮を除いた果肉をつぶして使います。"),
      ("酸味", "果汁がついて、口のまわりが赤くなることもあります。気になったら時刻と写真を残しておくと、受診のときに伝えやすくなります。")],
     [("果汁は、離乳食を始める前から飲ませたほうがいいですか？", "ガイドには、離乳を始める前に果汁を与えることの栄養学的な意義は認められていない、と書かれています。")]),
    ("sasami", "ささみ", "ささみ", "肉",
     G_PROGRESS + "「食べやすく調理した脂肪の少ない肉類」を増やしていく、「脂肪の多い肉類は少し遅らせる」と書かれています。ささみは脂肪の少ない部位です。鶏肉は加工食品の表示が推奨されている品目のひとつです。",
     "meat", ("推奨", "鶏肉"),
     [("中までしっかり加熱", "鶏肉は中心までしっかり火を通します。"),
      ("ぱさつきやすい", "ささみはぱさつきやすいので、ゆで汁やとろみでのばすと食べやすくなります。")],
     [("ささみと鶏ひき肉、どちらから？", "ガイドに順番の決まりはありません。「脂肪の少ない肉類」から、とされているので、ささみや脂の少ないひき肉を選ぶ家庭もあります。")]),
    ("toriniku", "鶏ひき肉", "鶏ひき肉", "肉",
     G_PROGRESS + "「食べやすく調理した脂肪の少ない肉類」を増やしていく、「脂肪の多い肉類は少し遅らせる」と書かれています。鶏肉は加工食品の表示が推奨されている品目のひとつです。",
     "meat", ("推奨", "鶏肉"),
     [("脂の少ないものを", "ひき肉は部位によって脂の量が違います。むね肉やささみのひき肉は脂が少なめです。"),
      ("中までしっかり加熱", "ひき肉は中心までしっかり火を通します。ぽろぽろして食べにくいときは、とろみでまとめます。")],
     []),
    ("tofu", "豆腐", "豆腐", "大豆",
     "ガイドには、おかゆや野菜に慣れたら「豆腐や白身魚、固ゆでした卵黄など」と種類を増やしていく、と書かれています。離乳初期のたんぱく質として名前が挙がっている食材です。大豆は加工食品の表示が推奨されている品目のひとつです。",
     "tofu", ("推奨", "大豆"),
     [("加熱してから", "はじめての日は、ゆでるなど加熱してからつぶして使う家庭もあります。"),
      ("絹と木綿", "なめらかにしやすいのは絹ごし豆腐です。時期に合わせて形を残していきます。")],
     []),
    ("tonyu", "豆乳", "豆乳", "大豆",
     G_PROGRESS + "「豆類」を増やしていく、と書かれています。豆乳の個別の時期は書かれていません。大豆は加工食品の表示が推奨されている品目のひとつです。",
     None, ("推奨", "大豆"),
     [("無調整を選ぶ", "調製豆乳や豆乳飲料には、砂糖や油、香料などが入っていることがあります。原材料が大豆と水だけの無調整豆乳が使いやすい種類です。"),
      ("料理に少しずつ", "スープやパンがゆなど、料理に少し使うところから。はじめての日は、ほかの新しい食材と重ねないようにします。")],
     []),
    ("natto", "納豆", "納豆", "大豆",
     G_PROGRESS + "「豆類」を増やしていく、と書かれています。納豆の個別の時期は書かれていません。大豆は加工食品の表示が推奨されている品目のひとつです。",
     None, ("推奨", "大豆"),
     [("ひきわりが扱いやすい", "粒のままよりも、ひきわり納豆や刻んだものが食べやすくなります。"),
      ("付属のたれ", "たれやからしは使わずに。")],
     []),
    ("kinako", "きな粉", "きな粉", "大豆",
     G_PROGRESS + "「豆類」を増やしていく、と書かれています。きな粉の個別の時期は書かれていません。大豆は加工食品の表示が推奨されている品目のひとつです。",
     None, ("推奨", "大豆"),
     [("粉のままは、むせやすい", "粉のまま口に入れるとむせやすいので、おかゆやヨーグルトなどに混ぜて使います。"),
      ("砂糖入りに注意", "砂糖を混ぜたきな粉も売られています。原材料が大豆だけのものを選びます。")],
     []),
    ("shirasu", "しらす", "しらす", "魚",
     "ガイドには、おかゆや野菜に慣れたら「白身魚」などと種類を増やし、離乳が進むにつれ「魚は白身魚から赤身魚、青皮魚へ」と書かれています。しらすの個別の時期は書かれていません。",
     "fish", (None, None),
     [("塩抜き", "しらす干しには塩が使われています。熱湯をかけたり、さっとゆでたりすると塩分を減らせます。"),
      ("えび・かにが混ざることがある", "しらすの漁では、小さなえびやかにが混ざることがあり、袋に注意書きがある商品もあります。えび・かにを食べたことがない時期は、表示を確かめ、混ざっていないか見てから使います。")],
     []),
    ("saba", "さば", "さば", "魚",
     "ガイドには、離乳が進むにつれ「魚は白身魚から赤身魚、青皮魚へ」と進めていく、と書かれています。さばは青皮魚（青魚）で、白身魚や赤身魚に慣れてからの食材です。さばは加工食品の表示が推奨されている品目のひとつです。",
     "fish", ("推奨", "さば"),
     [("新鮮なものを、しっかり加熱", "青魚は鮮度が落ちやすい魚です。新しいものを中までしっかり加熱します。"),
      ("骨と皮", "小骨と皮を取り除き、ほぐしてから時期の固さに合わせます。"),
      ("缶詰や加工品の塩分", "さばの水煮缶やみそ煮は塩分が入っています。使う場合は表示を確かめ、量を少なくします。")],
     []),
    ("ebi", "えび", "えび", "甲殻類",
     "えびの開始時期は、ガイドには書かれていません。えびは加工食品の表示が義務になっている品目です。",
     None, ("義務", "えび"),
     [("ほかの食材に慣れてから", "ガイドは食べられる食材の種類を少しずつ増やしていく進め方です。えびは、魚や肉など、ほかのたんぱく質の食材に慣れてから試す家庭もあります。"),
      ("しっかり加熱して細かく", "中までしっかり火を通し、時期の固さに合わせて細かくします。"),
      ("えび・かにが混ざる食品", "しらす干しや練り物などには、えびやかにが入っていたり混ざったりしている食品があります。表示を確かめます。")],
     [("えびとかには、同じように考えればいいですか？", "どちらも表示が義務の品目で、別々に表示されます。はじめて食べた日は、それぞれ分けて記録しておくと、あとで見返しやすくなります。")]),
    ("peanut", "ピーナッツ", "ピーナッツ", "ナッツ",
     "ピーナッツ（落花生）の開始時期は、ガイドには書かれていません。落花生は加工食品の表示が義務になっている品目です。また消費者庁は、窒息や誤嚥（ごえん）の事故を防ぐため、<b>硬い豆やナッツ類は5歳以下の子どもには食べさせない</b>よう呼びかけています。",
     None, ("義務", "落花生（ピーナッツ）"),
     [("粒のまま・砕いたものは与えない", "消費者庁は、小さく砕いた場合でも気管に入ると肺炎や気管支炎の原因になることがある、としています。兄姉が食べているときも、5歳以下の子が欲しがっても与えないように。"),
      ("加工品の表示", "お菓子やドレッシング、カレールウなどに入っていることがあります。表示を確かめます。"),
      ("湿疹がある・アレルギーと言われている", "湿疹がある・食物アレルギーと診断されている場合は、自己判断で試さず、主治医の先生に相談してください。")],
     [("ピーナッツバターは使えますか？", "このページでは、ピーナッツを始める時期や形はおすすめしていません。ガイドにも個別の記載がありません。湿疹がある・アレルギーの心配がある場合は、主治医の先生に相談してください。")]),
    ("goma", "ごま", "ごま", "種実",
     "ごまの開始時期は、ガイドには書かれていません。ごまは加工食品の表示が推奨されている品目のひとつです。",
     None, ("推奨", "ごま"),
     [("粒のままより、すりごま", "粒のままのごまは消化されにくく、そのまま出てくることがあります。すりごまや練りごまを少量から。"),
      ("ごま油・ドレッシング", "ごま油やドレッシングなど、ごまを使った加工品もあります。表示を確かめます。")],
     []),
    ("zenran", "全卵", "全卵", "卵",
     "ガイドには、離乳が進むにつれ「卵は卵黄から全卵へ」と進めていく、と書かれています。目安量の表では、離乳中期が「卵黄1〜全卵1/3」です。卵は加工食品の表示が義務になっている品目です。",
     "egg", ("義務", "卵"),
     [("卵黄に慣れてから", "はじめは固ゆでの卵黄から。卵黄に慣れてから、卵白を含む全卵へ進めます。詳しい流れと記録表は<a href=\"/kodomo/rinyushoku/tamago/\">離乳食の卵の進め方</a>にまとめています。"),
      ("しっかり加熱", "こども家庭庁の「離乳スタートガイド」は、卵はしっかり加熱したものを、としています。"),
      ("湿疹があるとき", "日本小児アレルギー学会の提言は、湿疹のある赤ちゃんの卵は医師の管理のもとで、としています。")],
     []),
    # --- 2026-12 追加の10食材 ---
    ("nasu", "なす", "なす", "野菜", G_VEG % "なす", "veg", (None, None),
     [("皮をむいて、やわらかく", "皮は固く口に残りやすいので、むいてからやわらかく加熱し、時期の固さに合わせてつぶしたり刻んだりします。"),
      ("切ったら水にさらす", "切ったあと水にさらすと、あくが抜けて変色しにくくなります。")],
     []),
    ("tomato", "トマト", "トマト", "野菜", G_VEG % "トマト", "veg", (None, None),
     [("皮と種を除く", "皮は口に残りやすいので、湯むきして種を除き、果肉をつぶして使います。"),
      ("ミニトマトは丸ごと与えない", ROUND_TIP),
      ("口のまわりが赤くなったら", RED_TIP)],
     [("ミニトマトは、いつから丸ごと食べられますか？", "このページでは年齢の線引きはしていません。消費者庁は、乳幼児には4等分する、調理して軟らかくするなどして、よくかんで食べさせるよう呼びかけています。")]),
    ("broccoli", "ブロッコリー", "ブロッコリー", "野菜", G_VEG % "ブロッコリー", "veg", (None, None),
     [("穂先をやわらかく", "つぼみの部分（穂先）をやわらかくゆで、時期の固さに合わせてつぶしたり刻んだりします。"),
      ("茎は固い", "茎は繊維が多く固い部分です。使う場合は皮を厚くむき、やわらかくなるまで加熱します。")],
     []),
    ("daikon", "大根", "大根", "野菜", G_VEG % "大根", "veg", (None, None),
     [("皮を厚めにむいて、やわらかく", "皮の近くは繊維が多いので、厚めにむいてからやわらかく煮て、時期の固さに合わせてつぶしたり刻んだりします。"),
      ("辛みのある生は使わない", "大根おろしなど生のままは辛みがあります。離乳食では加熱して使います。")],
     []),
    ("cabbage", "キャベツ", "キャベツ", "野菜", G_VEG % "キャベツ", "veg", (None, None),
     [("やわらかい葉の部分を", "芯や太い葉脈は固いので取り除き、葉の部分をやわらかくゆでて使います。"),
      ("繊維を断つように刻む", "繊維が口に残りやすい野菜です。ゆでてから細かく刻んだり、すりつぶしたりします。")],
     []),
    ("piman", "ピーマン", "ピーマン", "野菜", G_VEG % "ピーマン", "veg", (None, None),
     [("種とわたを取る", "へた・種・白いわたを取り除いてから加熱します。"),
      ("皮が口に残りやすい", "薄い皮が口に残りやすいので、やわらかくゆでてから細かく刻みます。皮をむいて使う家庭もあります。")],
     []),
    ("ichigo", "いちご", "いちご", "果物", G_VEG % "いちご", "veg", (None, None),
     [("つぶして、時期に合わせて形を残す", "へたを取ってよく洗い、初期はなめらかにつぶします。時期に合わせて少しずつ形を残していきます。"),
      ("丸ごとは与えない", ROUND_TIP + "丸い形のまま口に入る大きさの果物は、小さく切ってから。"),
      ("口のまわりが赤くなったら", RED_TIP)],
     []),
    ("hijiki", "ひじき", "ひじき", "海藻",
     G_PROGRESS + "肉類・豆類・野菜とならんで、海藻も種類を増やしていく食材として挙げられています。ひじきの個別の時期は書かれていません。",
     None, (None, None),
     [("水でもどして、ゆでこぼす", "農林水産省の調査では、乾燥ひじきに含まれる無機ヒ素は、水戻しで5割程度、水戻しのあとにさらにゆでる「ゆでこぼし」で9割程度まで減りました。もどした水やゆで汁は料理に使わずに捨てます。"),
      ("やわらかく煮て、細かく刻む", "長いままは飲み込みにくいので、やわらかく煮てから細かく刻みます。")],
     [("ひじきのヒ素が心配です。食べさせないほうがいいですか？", "このページでは、食べさせる・食べさせないの判断はしません。農林水産省は、無機ヒ素は水に溶けるので、水洗い・水戻し・ゆでこぼしで減らせる、としています。心配な場合は、かかりつけの先生や自治体の栄養相談で聞いてみてください。")]),
    ("tuna", "ツナ", "ツナ", "魚",
     "ガイドには、離乳が進むにつれ「魚は白身魚から赤身魚、青皮魚へ」と進めていく、と書かれています。ツナ缶の原料のまぐろやかつおは赤身魚です。ツナ缶の個別の時期は書かれていません。",
     "fish", (None, None),
     [("原材料と食塩を確かめる", "ツナ缶には油漬けと水煮があり、食塩や調味料が入っているものと入っていないものがあります。原材料と、栄養成分表示の「食塩相当量」を確かめます。"),
      ("汁を切って、ほぐす", "汁を切り、時期の固さに合わせて細かくほぐします。ぱさつくときは、おかゆや野菜に混ぜると食べやすくなります。")],
     []),
    ("koyadofu", "高野豆腐", "高野豆腐", "大豆",
     G_PROGRESS + "「豆類」を増やしていく、と書かれています。高野豆腐の個別の時期は書かれていません。大豆は加工食品の表示が推奨されている品目のひとつです。",
     None, ("推奨", "大豆"),
     [("すりおろすと使いやすい", "乾いたまますりおろすと粉になり、おかゆや汁物に混ぜて使えます。粉のまま口に入れるとむせやすいので、必ず水分に混ぜて加熱します。"),
      ("もどして使うとき", "もどして使う場合は、やわらかく煮てから、時期の固さに合わせて細かく刻みます。")],
     [("豆腐と高野豆腐は、同じ量でいいですか？", "ガイドの目安量にあるのは「豆腐」で、高野豆腐の量は書かれていません。高野豆腐は豆腐を凍らせて乾かした食品で、同じ重さでも中身が濃くなっています。はじめての日は1さじから、が基本です。")]),
    # --- 2026-12-20 追加の5食材 ---
    ("okayu", "おかゆ（米）", "おかゆ", "穀類",
     "<b>離乳食の最初の食材です。</b>ガイドには「離乳の開始は、おかゆ（米）から始める」と書かれています。離乳の開始は、生後5〜6か月ごろが目安です。首のすわりがしっかりして寝返りができる、5秒以上座れる、食べ物に興味を示す、スプーンなどを口に入れても舌で押し出すことが少なくなる、が始めるサインとされています。",
     "grain", (None, None),
     [("はじめは「つぶしがゆ」", "ガイドは、はじめは「つぶしがゆ」とし、慣れてきたら粗つぶし、つぶさないまま、軟飯へと進める、としています。米粒が残らないように、すりつぶすか裏ごしします。"),
      ("10倍がゆの割合", "自治体の資料では、米1に対して水10で炊く「10倍がゆ」がよく紹介されています（札幌市は水10〜15としています）。ガイドには、何倍という数字は書かれていません。"),
      ("ごはんから作るとき", "さいたま市の資料では、ごはん40gに水250mlを加え、弱火で約20分煮て、火を止めて約10分蒸らす方法が紹介されています。"),
      ("作り置きは、小分けにして冷凍", "さいたま市の資料は、1回分ずつ冷凍して、1週間ほどで使い切るようすすめています。食べる前に、中まで熱くなるよう温め直し、人肌に冷まします。"),
      ("味つけはいりません", "塩やだしを足さなくても大丈夫です。<b>はちみつは、1歳になるまで与えないでください。</b>乳児ボツリヌス症のおそれがあります。")],
     [("おかゆを食べてくれません。", "ガイドは、離乳の始めのころは、食べる量より、飲み込むことや舌ざわりに慣れることを大切にする時期としています。固さや温度を少し変える、日を改める、などを試し、心配なときは健診や保健センターで相談してください。"),
      ("10倍がゆから、いつ固くしますか？", "日数の決まりはありません。つぶしがゆを上手に飲み込めるようになったら、水を少しずつ減らし、つぶし方を粗くしていきます。"),
      ("お米のアレルギーはありますか？", "米は、アレルギー表示の29品目には入っていません。ただ、どんな食べ物でも、症状が出ることはあります。気になる様子があれば、時刻と写真を残して受診してください。")]),
    ("ringo", "りんご", "りんご", "果物", G_VEG % "りんご" + "<b>離乳の完了期（12〜18か月ごろ）までは、加熱して与えます</b>（このページの上の注意を見てください）。りんごは、加工食品の表示が推奨されている品目のひとつです。",
     "veg", ("推奨", "りんご"),
     [("皮と芯を除いて、やわらかく煮る", "薄く切り、ひたひたの水で、スプーンで簡単につぶれるまで煮ます。電子レンジなら、水を少し足してふたをし、かたい所が残っていないか確かめます。"),
      ("時期に合わせてつぶす", "初期はなめらかにすりつぶし、そのあとは歯ぐきや舌でつぶせる固さと大きさにします。"),
      ("煮ても、大きいままは危険", "煮たりんごを大きいまま食べた0歳児の事故も報告されています。発達に合わせて小さくし、そばで見ながら食べさせます。"),
      ("口のまわりが赤くなったら", RED_TIP)],
     [("りんごは、いつから生で食べられますか？", "保育施設向けの国のガイドラインは、離乳の完了期までは加熱して提供する、としています。そのあとも、かむ力には差があるので、薄く切る、よくかんで食べる様子を見る、などの注意が必要です。迷うときは、健診で相談してください。"),
      ("すりおろしなら、生でもいいですか？", "すりおろした生のりんごを食べたあとに、0歳児が亡くなった事故が報告されています。離乳期は、すりおろしも加熱してから与えてください。"),
      ("りんごジュースは、飲ませたほうがいいですか？", "ガイドには、離乳を始める前に果汁を与えることの栄養学的な意義は認められていない、と書かれています。")]),
    ("kiwi", "キウイ", "キウイ", "果物", G_VEG % "キウイ" + "キウイは、加工食品の表示が推奨されている品目のひとつです。",
     "veg", ("推奨", "キウイフルーツ"),
     [("アレルギーの報告がある果物です", "消費者庁の令和6年度の調査では、食べてすぐに症状が出て受診した人の原因食物のうち、キウイは1.3％（80例）でした。はじめての日は1さじだけにし、食べたあとの様子を見ます。"),
      ("よく熟したものを", "かたいキウイは酸味が強く、口がぴりぴりすることがあります。やわらかく熟したものを選びます。"),
      ("皮と中心の白い芯を除く", "皮をむき、かたい芯を除いて、時期の固さに合わせてつぶします。種が気になるときは、裏ごしします。"),
      ("口のまわりが赤い・かゆがる", "果汁の刺激のことも、アレルギーのこともあり、見た目では分けられません。それ以上食べさせず、時刻と写真を残して受診してください。")],
     [("キウイは、加熱したほうがいいですか？", "ガイドには、キウイの加熱についての記載はありません。加熱しても、アレルギーが起こらなくなるとは限りません。心配なときは、はじめる前に小児科で相談してください。"),
      ("グリーンとゴールドは、どちらがいいですか？", "どちらがよいと書いた国の資料は、見つけられませんでした。どちらも、はじめての日は1さじからです。")]),
    ("sake", "鮭", "鮭", "魚",
     G_SHIROMI % "鮭の個別の時期は書かれていません。鮭は、身は赤いものの白身魚に分類される魚です。ただ脂が多めなので、たらなどの脂の少ない白身魚に慣れてから使う家庭もあります。鮭は、加工食品の表示が推奨されている品目のひとつです。",
     "fish", ("推奨", "さけ"),
     [("「生鮭」を選ぶ", "塩鮭や鮭フレークは塩分が多いので、離乳食には、味のついていない「生鮭」の切り身を使います。「生鮭」は、生で食べられるという意味ではありません。"),
      ("中まで完全に火を通す", ANISAKIS_TIP),
      ("骨と皮を除く", "加熱してから身をほぐし、小骨が残っていないか、指でさわって確かめます。"),
      ("ぱさつくとき", "おかゆや、とろみをつけた野菜のスープに混ぜると、飲み込みやすくなります。")],
     [("鮭は、いつから食べられますか？", "ガイドに鮭の個別の時期はありません。白身魚は、おかゆや野菜に慣れてから、とされています。はじめての日は、よく加熱した生鮭を1さじからです。"),
      ("鮭フレークは使えますか？", "市販の鮭フレークは、塩や油、調味料が入っているものが多くあります。離乳食のあいだは、生鮭を加熱してほぐすほうが、味の濃さを合わせやすくなります。"),
      ("鮭が食べられたら、いくらも大丈夫ですか？", "別の食べ物として考えます。いくらは、表示が推奨されている別の品目で、アレルギーの報告も多い食べ物です。生ものでもあるので、離乳食には使いません。")]),
    ("tara", "たら", "たら", "魚",
     G_SHIROMI % "たらは白身魚ですが、個別の時期は書かれていません。脂が少なく、加熱すると身がほぐれやすい魚です。",
     "fish", (None, None),
     [("「生だら」を選ぶ", "塩だらは塩分が多いので、離乳食には、味のついていない「生だら」を使います。「生だら」は、生で食べられるという意味ではありません。"),
      ("中まで完全に火を通す", ANISAKIS_TIP + "たらも、原因になった魚として報告されています（食品安全委員会）。"),
      ("骨と皮を除く", "太い骨のほかに小骨が残ることがあります。ほぐしながら、指でさわって確かめます。"),
      ("とろみをつける", "ほぐした身は口の中でぱらつくことがあります。おかゆに混ぜるか、とろみをつけます。")],
     [("塩だらは、塩抜きすれば使えますか？", "塩抜きをしても、どのくらい塩が残るかは分かりにくいものです。離乳食のあいだは、生だらを選ぶほうが安心です。"),
      ("銀だらも、同じように使えますか？", "銀だらは、名前は似ていますが別の仲間の魚で、脂が多めです。はじめての白身魚には、脂の少ないたらや鯛、ひらめなどが使いやすいです。"),
      ("たらこは食べられますか？", "たらことは別に考えます。塩分が多いので、離乳食には向きません。")]),
]
FOOD_SRCS = {"okayu": [SRC_SAPPORO_KAYU, SRC_SAITAMA_KAYU, SRC_HONEY], "ringo": [SRC_CFA_JIKO, SRC_GOEN], "kiwi": [SRC_FA_CAA_SURVEY], "sake": [SRC_ANISAKIS, SRC_NIPPON_SAKE], "tara": [SRC_ANISAKIS, SRC_FSC_ANISAKIS],
             "peanut": [SRC_CAA_NUTS], "tomato": [SRC_CAA_ROUND], "ichigo": [SRC_CAA_ROUND], "hijiki": [SRC_MAFF_HIJIKI]}
FOOD_NEW = {**{s: "2026-12-20" for s in ("okayu", "ringo", "kiwi", "sake", "tara")}, **{s: "2026-12-19" for s in ("nasu", "tomato", "broccoli", "daikon", "cabbage", "piman", "ichigo", "hijiki", "tuna", "koyadofu")}}
FOOD_GROUPS = [("おかゆ（米）", ["okayu"]), ("野菜", ["tomato", "broccoli", "nasu", "daikon", "cabbage", "piman"]), ("果物", ["ringo", "banana", "mikan", "ichigo", "kiwi"]),
               ("大豆", ["tofu", "tonyu", "natto", "kinako", "koyadofu"]), ("魚", ["shirasu", "tara", "sake", "tuna", "saba"]), ("肉", ["sasami", "toriniku"]),
               ("卵", ["zenran"]), ("乳製品", ["yogurt", "gyunyu", "cheese"]), ("穀類（小麦）", ["udon", "pan", "ofu"]),
               ("海藻", ["hijiki"]), ("えび・ナッツ・ごま", ["ebi", "peanut", "goma"])]
FOOD_PUBLISHED = "2026-12-04"


# 冒頭（早見表のすぐ下）に出す大事な注意
FOOD_ALERT = {"ringo": '<h2 class="h2s first">生のりんごは、離乳期には与えないでください</h2>\n'
              '<p class="intro">りんごは、かんで細かくなっても、のどに詰まりやすい食べ物です。保育施設向けの国のガイドラインは、<b>離乳の完了期までは加熱して提供する</b>、としています。<b>薄く切ったものや、すりおろした生のりんご</b>でも、0〜1歳の死亡事故が報告されています。</p>'}


def food_path(slug):
    return "/kodomo/rinyushoku/%s/" % slug


def food_label(f):
    return "離乳食の%s" % f[2]


def food_desc(f):
    slug, name, nm, grp, guide, amt, (lv, item), tips, _ = f
    s = {"義務": "表示義務の品目（%s）" % item, "推奨": "表示推奨の品目（%s）" % item}.get(lv, "アレルギー表示の対象外")
    return "いつから・月齢別の量と固さ・%s" % s


def build_foods():
    col = "allergy"
    by = {f[0]: f for f in FOODS}
    for f in FOODS:
        slug, name, nm, grp, guide, amt, (lv, item), tips, extra = f
        path = food_path(slug)
        PUBLISHED.setdefault(path, FOOD_NEW.get(slug, FOOD_PUBLISHED))
        # アレルギー表示
        if lv == "義務":
            lab = "<b>%s</b>は、加工食品のラベルに必ず書かれる<b>表示義務の9品目</b>のひとつです。" % item
        elif lv == "推奨":
            lab = "<b>%s</b>は、できるだけ表示するようすすめられている<b>表示推奨の20品目</b>のひとつです。" % item
        elif item:
            lab = "%sそのものは、アレルギー表示の29品目には入っていません（品目にあるのは「%s」です）。" % (nm, item)
        else:
            lab = "%sそのものは、アレルギー表示の29品目には入っていません。" % nm
        lab += "表示の品目かどうかは、加工食品のラベルの決まりです。食べさせる順番や、アレルギーの起こりやすさを決めるものではありません。"
        # 目安量
        if amt:
            g, m, l, c = GUIDE_AMT[amt]
            amt_html = ('<div class="tablewrap"><table class="bcs wtab">\n    <tr><th>時期</th><th>1回あたりの目安（%s）</th></tr>\n'
                        '    <tr><th>離乳初期<br><small>5〜6か月ごろ</small></th><td>1さじから。量の数字はなし</td></tr>\n'
                        '    <tr><th>離乳中期<br><small>7〜8か月ごろ</small></th><td>%s</td></tr>\n'
                        '    <tr><th>離乳後期<br><small>9〜11か月ごろ</small></th><td>%s</td></tr>\n'
                        '    <tr><th>離乳完了期<br><small>12〜18か月ごろ</small></th><td>%s</td></tr>\n</table></div>'
                        '<p class="aside">「授乳・離乳の支援ガイド」の「離乳の進め方の目安」の、%sの欄です。%s'
                        'ガイドは「あくまでも目安であり、子どもの食欲や成長・発達の状況に応じて調整する」としています。</p>'
                        % (g, m, l, c, g, "たんぱく質は、魚・肉・豆腐・卵・乳製品のうち1つを使う場合の量です。" if amt in ("fish", "meat", "tofu", "egg", "milk") else ""))
        else:
            amt_html = '<p class="intro">%sの量の目安は、ガイドの「離乳の進め方の目安」には個別に書かれていません。はじめての日は1さじから、が基本です。</p>' % nm
        forms = '<div class="tablewrap"><table class="bcs wtab">\n    <tr><th>時期</th><th>固さの目安</th></tr>\n%s\n</table></div>' % "\n".join(
            "    <tr><th>%s</th><td>%s</td></tr>" % x for x in FORMS)
        tips_html = '<ul class="karte">\n%s\n</ul>' % "\n".join("  <li><div><b>%s</b><p>%s</p></div></li>" % t for t in tips)
        qas = [("はじめての%sは、どのくらいの量から？" % nm, "ガイドでは、新しい食品を始めるときは、離乳食用のスプーンで1さじずつ与え、子どもの様子をみながら量を増やしていく、としています。"),
               ("アレルギーが心配なので、遅らせたほうがいいですか？", "ガイドには、食物アレルギーの発症を心配して特定の食べ物を始める時期を遅らせても、予防になるという科学的な根拠はない、と書かれています。一方で、湿疹がある・すでに食物アレルギーと診断されている場合は、自己判断せず、必ず医師の指示のもとで進めることとされています。")]
        qas += extra
        qas.append(("食べたあと、口のまわりが赤くなったら？", "それ以上食べさせず、様子を見ながら受診を考えてください。息苦しそう・ぐったりしている・くり返し吐くなどのときは、すぐに救急を受診してください。食べた時刻・量と、症状が出た時刻・写真があると伝えやすくなります。"))
        faq_h, faq_ld = faq(qas)
        srcs = [SRC_CFA_GUIDE, SRC_CAA_ALLERGY]
        srcs += FOOD_SRCS.get(slug, [])
        if slug == "zenran":
            srcs += [SRC_CFA_START, SRC_JSPACI_EGG]
        srcs.append(SRC_ALLERGY_PORTAL)
        lv_s = {"義務": "表示義務の品目（%s）" % item, "推奨": "表示推奨の品目（%s）" % item}.get(lv, "29品目の対象外")
        amt_s = ("中期 %s／後期 %s／完了期 %s（ガイドの「%s」の欄・1回あたり）" % (GUIDE_AMT[amt][1], GUIDE_AMT[amt][2], GUIDE_AMT[amt][3], GUIDE_AMT[amt][0])) if amt else "ガイドに個別の数字はありません"
        quick = ('<div class="tablewrap"><table class="bcs wtab">\n'
                 '    <tr><th>はじめての日</th><td>離乳食用のスプーンで1さじから。新しい食材は1回に1つ</td></tr>\n'
                 '    <tr><th>月齢別の量</th><td>%s</td></tr>\n'
                 '    <tr><th>固さ</th><td>初期はなめらかにすりつぶす → 中期は舌でつぶせる → 後期は歯ぐきでつぶせる固さ</td></tr>\n'
                 '    <tr><th>アレルギー表示</th><td>%s</td></tr>\n</table></div>' % (amt_s, lv_s))
        body = "\n".join([
            '<p class="intro">離乳食の<b>%s</b>について、国の「授乳・離乳の支援ガイド」に書かれている時期、月齢別の量と固さ、アレルギー表示の扱い、記録の残し方をまとめました。</p>' % nm,
            quick,
            FOOD_ALERT.get(slug, ""),
            sec("%sは、いつから？" % nm),
            '<p class="intro">%s</p>' % guide,
            '<p class="aside">ガイド全体の流れ: %s。</p>' % GUIDE_FLOW,
            sec("はじめての日の量と、月齢別の固さ"),
            steps_html(["<b>1さじから。</b>ガイドは、新しい食品は離乳食用のスプーンで1さじずつ与え、様子をみながら量を増やしていく、としています。",
                        "<b>1回に新しい食材は1つ。</b>同じ日に新しいものを重ねないと、様子が変わったときに原因を考えやすくなります。",
                        "<b>受診できる時間帯に。</b>何かあってもすぐ病院にかかれる、平日の日中が安心です。"]),
            forms,
            sec("月齢別の量の目安"), amt_html,
            sec("アレルギー表示との関係"), '<p class="intro">%s</p>' % lab,
            sec("%sで気をつけたいこと" % nm), tips_html,
            sec("はじめて食べた日を記録する"),
            '<p class="intro">食べた日・量・様子を残しておくと、受診のときに「いつ・何を・どれだけ」がすぐ伝わります。印刷して使える<a href="/kodomo/rinyushoku/check/">離乳食の食材チェック表</a>に、%sの行も書き足せます。</p>' % nm,
            appcard('食べたものや症状の経過は、<a href="/arekko/">アレルギーっ子ノート</a>でも残せます。'),
            sec("よくある質問"), faq_h,
            sources_html(srcs),
            '<p class="disclaimer">このページは、国のガイドに書かれていることと、記録の残し方の紹介です。食べさせる時期・量・順番の判断はしません。湿疹がある・食物アレルギーと診断されている・心配な症状がある場合は、主治医の先生の指示に従ってください。</p>'])
        sib = [by[s] for g, ss in FOOD_GROUPS if f[0] in ss for s in ss if s != f[0]]
        rel = [("離乳食の食材チェック表", "/kodomo/rinyushoku/check/", "はじめて食べた日・量・様子。アレルギー表示29品目つき")]
        rel += [(food_label(x), food_path(x[0]), food_desc(x)) for x in sib[:2]]
        if slug != "zenran":
            rel.append(("離乳食の卵の進め方", "/kodomo/rinyushoku/tamago/", "卵黄から全卵へ。ガイドの目安量と記録表"))
        rel.append(("離乳食 はじめての食材一覧", "/kodomo/rinyushoku/", "35の食材ごとに、いつから・量・表示"))
        write_page(path, "離乳食の%s｜いつから？月齢別の量と固さ、アレルギー表示" % nm,
                   "離乳食の%sはいつから？こども家庭庁「授乳・離乳の支援ガイド」に書かれている時期、初期・中期・後期・完了期の量と固さ、はじめての日の進め方（1さじから）、アレルギー表示の扱い、気をつけたいこと、記録の残し方。" % (nm, ),
                   "離乳食の%s" % nm, "いつから？ 月齢別の量と固さ", body,
                   crumbs=[("子ども", "/kodomo/"), ("離乳食 はじめての食材", "/kodomo/rinyushoku/"), (nm, path)],
                   color=col, extra_ld=[faq_ld], article=True, related=rel)

    # 一覧
    path = "/kodomo/rinyushoku/"
    PUBLISHED.setdefault(path, FOOD_PUBLISHED)
    parts = ['<p class="intro">離乳食で「はじめて食べさせる」ときに調べることが多い35の食材について、国の「授乳・離乳の支援ガイド」に書かれていること、はじめての日の量と形、加工食品のアレルギー表示の扱いを、1食材1ページにまとめています。</p>',
             sec("ガイドにある、離乳食の進め方"),
             steps_html(["離乳の開始は、<b>おかゆ（米）</b>から。新しい食品は、離乳食用のスプーンで<b>1さじずつ</b>。",
                         "慣れてきたら、じゃがいもや人参などの<b>野菜、果物</b>。",
                         "さらに慣れたら、<b>豆腐や白身魚、固ゆでした卵黄</b>など。",
                         "離乳が進むにつれ、魚は白身魚から赤身魚・青皮魚へ、卵は卵黄から全卵へ。脂肪の少ない肉類・豆類・野菜・海藻と種類を増やし、ヨーグルトや塩分・脂肪の少ないチーズも。牛乳を飲みものとして与えるのは1歳を過ぎてから。"])]
    for g, ss in FOOD_GROUPS:
        parts += [sec(g), cards([(by[s][1], food_path(s), food_desc(by[s]), None) for s in ss])]
    parts += [sec("記録の道具"),
              cards([("離乳食の進め方カレンダー", "/kodomo/rinyushoku/calendar/", "月齢別の早見表と、印刷できる1か月のカレンダー", None),
                     ("離乳食の食材チェック表", "/kodomo/rinyushoku/check/", "はじめて食べた日・量・様子。アレルギー表示29品目つき。印刷できます", None),
                     ("離乳食の卵の進め方", "/kodomo/rinyushoku/tamago/", "卵黄から全卵へ。国のガイドの目安量と記録表", None)]),
              sources_html([SRC_CFA_GUIDE, SRC_CAA_ALLERGY]),
              '<p class="disclaimer">このページは、国のガイドに書かれていることと、記録の残し方の紹介です。食べさせる時期・量・順番の判断はしません。湿疹がある・食物アレルギーと診断されている・心配な症状がある場合は、主治医の先生の指示に従ってください。</p>']
    write_page(path, "離乳食の食材一覧｜35食材のいつから・月齢別の量・アレルギー表示",
               "離乳食でよく使う35の食材（おかゆ・りんご・鮭・トマト・ブロッコリー・なす・いちご・バナナ・豆腐・納豆・ヨーグルト・うどん・しらす・ツナ・ささみ・ひじき・全卵など）について、こども家庭庁「授乳・離乳の支援ガイド」の記載、はじめての日の量と形、アレルギー表示の扱いを1食材1ページで。",
               "離乳食 はじめての食材", "35の食材の、いつから・量・表示", "\n".join(parts),
               crumbs=[("子ども", "/kodomo/"), ("離乳食 はじめての食材", path)], color=col, article=True,
               related=[("離乳食の食材チェック表", "/kodomo/rinyushoku/check/", "はじめて食べた日・量・様子。アレルギー表示29品目つき"),
                        ("離乳食の卵の進め方", "/kodomo/rinyushoku/tamago/", "卵黄から全卵へ。ガイドの目安量と記録表"),
                        ("子どもの食物アレルギーと、おうちの記録", "/kodomo/allergy/", "食べたもの・症状・負荷試験の経過")])


# ---------- 体重の目安（猫・犬） ----------
SRC_KIENZLE = ("Kienzle E, Moik K. A pilot study of the body weight of pure-bred client-owned adult cats. Br J Nutr 2011",
               "https://www.cambridge.org/core/journals/british-journal-of-nutrition/article/pilot-study-of-the-body-weight-of-purebred-clientowned-adult-cats/AE1E83F87E2C8921C8D0A38D40C0DC2B",
               "理想体型（BCS5）の猫の、品種別・オスメス別の平均体重")
SRC_MURPHY = ("Murphy BA, et al. Frontiers in Veterinary Science 2023", "https://www.frontiersin.org/journals/veterinary-science/articles/10.3389/fvets.2023.1241080/full",
              "成猫の理想体重は2〜7kgと幅がある")
SRC_JFMS_KITTEN = ("Assessment of body weight for age determination in kittens. J Feline Med Surg 2019", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10814655",
                   "子猫の週齢ごとの実測体重、「1か月で約450g」の目安と、その限界")
SRC_FCI = ("FCI（国際畜犬連盟）犬種標準", "https://www.fci.be/en/Nomenclature/", "犬種ごとの体重・体高の規定（JKCはFCIに加盟）")
SRC_AKC = ("AKC（アメリカンケネルクラブ）犬種標準", "https://www.akc.org/expert-advice/dog-breeds/", "FCIに体重の規定がない犬種の参考値")
SRC_JKC_REG = ("ジャパンケネルクラブ「犬種別犬籍登録頭数」2025年", "https://www.jkc.or.jp/archives/enrollment/", "掲載する犬種の選び方（登録の多い順）")

CAT_BREEDS = [("メインクーン", 6.1, 4.8), ("サイベリアン", 5.3, 4.1), ("ノルウェージャン・フォレスト・キャット", 5.1, 3.9),
              ("ブリティッシュ・ショートヘア", 5.1, 3.6), ("ラグドール", 4.8, 4.2), ("バーマン", 4.3, 3.5), ("ソマリ", 4.2, 3.1),
              ("ロシアンブルー", 4.2, 2.9), ("ペルシャ", 4.1, 3.1), ("アビシニアン", 4.1, 2.8), ("エキゾチック・ショートヘア", 4.0, 2.9),
              ("シャム／オリエンタル", 3.4, 2.9), ("血統のない猫（ヨーロピアン・ショートヘア）", 4.3, 3.4)]
KITTEN = [("生まれたとき", "約110g"), ("2週", "約300g"), ("4週（1か月）", "約480g"), ("6週", "約660g"), ("8週（2か月）", "約0.9〜1.0kg"),
          ("10週", "約1.2kg"), ("12週（3か月）", "約1.5kg"), ("14週", "約1.7kg"), ("16週（4か月）", "約1.9kg"), ("20週（5か月）", "約2.2kg")]
# (犬種, 体重, 出どころ)
DOG_BREEDS = [("トイ・プードル", "体重の規定なし（体高24〜28cm）", "FCI"),
              ("チワワ", "1〜3kg（理想1.5〜2.5kg）", "FCI"),
              ("ミニチュア・ダックスフンド", "FCIは規定なし（胸囲で区分）。AKCは約5kg（11ポンド）以下", "FCI・AKC"),
              ("ポメラニアン", "FCIは数値なし。AKCは約1.4〜3.2kg（3〜7ポンド）", "FCI・AKC"),
              ("ミニチュア・シュナウザー", "約4〜8kg", "FCI"),
              ("マルチーズ", "3〜4kg", "FCI"),
              ("フレンチ・ブルドッグ", "オス9〜14kg、メス8〜13kg", "FCI"),
              ("ヨークシャー・テリア", "3.2kgまで", "FCI"),
              ("シー・ズー", "4.5〜8kg（理想4.5〜7.5kg）", "FCI"),
              ("ゴールデン・レトリーバー", "FCIは規定なし。AKCはオス約29〜34kg、メス約25〜29kg", "FCI・AKC"),
              ("パグ", "理想6.3〜8.1kg", "FCI"),
              ("ウェルシュ・コーギー・ペンブローク", "オス10〜12kg、メス9〜11kg", "FCI"),
              ("ボーダー・コリー", "体重の規定なし（体高 オス53cm前後）", "FCI"),
              ("柴", "FCIは規定なし。AKCの平均の目安はオス約10kg、メス約8kg", "FCI・AKC"),
              ("キャバリア・キング・チャールズ・スパニエル", "5.4〜8kg", "FCI"),
              ("パピヨン", "2.5kg未満の区分と、オス2.5〜4.5kg・メス2.5〜5kgの区分", "FCI"),
              ("ラブラドール・レトリーバー", "FCIは規定なし。AKCはオス約29〜36kg、メス約25〜32kg", "FCI・AKC"),
              ("ジャック・ラッセル・テリア", "体高5cmにつき1kg（体高25cmで約5kg）", "FCI"),
              ("ビーグル", "体重の規定なし（体高33〜40cm）", "FCI"),
              ("秋田", "体重の規定なし（体高 オス67cm・メス61cm前後）", "FCI")]


def build_taiju():
    # 猫
    a, an, pet = "neko", "猫", "猫さん"
    path = "/neko/taiju/"
    btr = "\n".join("    <tr><th>%s</th><td>%.1fkg</td><td>%.1fkg</td></tr>" % b for b in CAT_BREEDS)
    ktr = "\n".join("    <tr><th>%s</th><td>%s</td></tr>" % k for k in KITTEN)
    qas = [("うちの子は平均より重いのですが、太りすぎですか？", "体重だけでは決められません。骨格の大きさで理想の体重は変わるので、体型の早見表（BCS）で肋骨の触れ方やくびれを見るのが基本です。論文でも、平均4kgを一律の基準にするのは適切ではないとされています。"),
           ("理想の体重は、どうやって決めればいいですか？", "体型が理想の範囲（BCS5前後）のときの体重を、その子の基準にするのが分かりやすい方法です。健康診断のときに、先生と一緒に確かめておくと安心です。"),
           ("生後2〜5か月の子猫は、何kgくらいですか？", "研究の平均では、2か月で約0.9〜1.0kg、3か月で約1.5kg、4か月で約1.9kg、5か月で約2.2kgです。3か月を過ぎると個体差が大きくなります。体重が増えない・減っているときは、早めに受診してください。"),
           ("1歳の猫の体重は、どのくらいですか？", "1歳だけを量った数字は、もとにした研究にありません。大人の体になる時期なので、上の成猫の平均（血統のない猫でオス約4.3kg、メス約3.4kg）が参考になります。大型の品種は、もっとゆっくり大きくなることがあります。"),
           ("子猫の体重から、月齢は分かりますか？", "論文では、体重で月齢を推定できるのはおよそ生後10週までで、それ以降は個体差が大きくなるとされています。"),
           ("体重はどのくらいの間隔で量ればいいですか？", "環境省のガイドラインは週に1回ほどを目安にしています。少しずつの変化は見た目では気づきにくいので、日付と一緒に残しておくと比べやすくなります。")]
    faq_h, faq_ld = faq(qas)
    body = "\n".join([
        '<p class="intro">成猫の理想の体重は<b>2〜7kgほど</b>と幅があり、品種・オスかメスか・骨格で大きく変わります。<br>理想体型（BCS5）の猫を量った研究の平均と、子猫の週齢ごとの体重をまとめました。</p>',
        sec("血統のない猫の平均体重"),
        '<p class="intro">ドイツで理想体型（BCS5）の猫を量った研究では、血統のない猫（ヨーロピアン・ショートヘア）の平均は<b>オス約4.3kg、メス約3.4kg</b>でした。どの品種でも、オスのほうがはっきり重い結果です。</p>',
        sec("品種別の平均体重（理想体型の猫）", "Kienzle & Moik（2011）より。量った頭数が少ない品種は外しています。"),
        '<div class="tablewrap"><table class="bcs wtab">\n    <tr><th>品種</th><th>オス</th><th>メス</th></tr>\n%s\n</table></div>' % btr,
        '<p class="aside">キャットショーと動物病院に来た猫を量った値で、去勢・避妊の有無でも差があります（例: オスのメインクーンは未去勢6.3kg、去勢済み4.9kg）。</p>',
        sec("子猫の体重の目安（週齢・月齢ごと）", "子猫を実際に量った研究の平均です。"),
        '<div class="tablewrap"><table class="bcs wtab">\n    <tr><th>週齢</th><th>平均体重</th></tr>\n%s\n</table></div>' % ktr,
        '<p class="aside">「生後1か月ごとに約450g（1ポンド）増える」という目安がよく使われますが、同じ論文は、体重で月齢が分かるのはおよそ10週までとしています。</p>',
        sec("体重の量り方"),
        steps_html(["%sを抱いて体重計に乗り、自分の体重を引きます（環境省のガイドラインの方法）。" % pet,
                    "同じ体重計・同じ時間帯（ごはんの前など）で量ると、変化が見やすくなります。",
                    "週に1回ほど量って、日付と一緒に残します。"]),
        sec("体重と一緒に見たいこと"),
        '<ul class="karte">\n'
        '  <li><div><b>体型（BCS）</b><p>肋骨の触れ方・くびれ・お腹の線。<a href="/neko/bcs/">体型の早見表</a></p></div></li>\n'
        '  <li><div><b>食べた量とカロリー</b><p><a href="/neko/calorie/">カロリー計算</a>で、今のごはんの量の目安を確かめられます。</p></div></li>\n'
        '  <li><div><b>飲んだ水の量</b><p>体重が減ってきたときは、水の量も一緒に。<a href="/neko/insuiryo/">飲水量の測り方</a></p></div></li>\n'
        '</ul>',
        '<p class="aside">体重を毎日・毎週つけるなら、<a href="/neko/">病気ごとの記録のまとめ</a>にあるアプリや記録表も使えます。</p>',
        sec("よくある質問"), faq_h,
        sources_html([SRC_KIENZLE, SRC_JFMS_KITTEN, SRC_MURPHY, SRC_ENV_BCS]),
        '<p class="disclaimer">このページの数字は、研究で量った猫の平均です。その子の体重が多いか少ないかを判断するものではありません。体重の増減が気になるときは、記録を持ってかかりつけの獣医さんにご相談ください。</p>'])
    write_page(path, "猫の体重 平均と標準｜品種別・オスメス別の表と子猫の月齢別体重",
               "猫の平均体重・標準体重の目安。理想体型（BCS5）の猫を量った研究から、血統のない猫（オス約4.3kg・メス約3.4kg）と品種別・オスメス別の平均、子猫の週齢ごとの体重をまとめました。体重の量り方と、体型（BCS）との見方も。",
               "猫の体重 平均と標準", "品種別・オスメス別と、子猫の週齢ごとの目安", body,
               crumbs=[("猫", "/neko/"), ("猫の体重", path)], color="brand", extra_ld=[faq_ld], article=True)

    # 犬
    path = "/inu/taiju/"
    dtr = "\n".join("    <tr><th>%s</th><td>%s</td><td>%s</td></tr>" % d for d in DOG_BREEDS)
    qas = [("犬種標準の体重から外れていたら、太りすぎ・やせすぎですか？", "犬種標準は、ドッグショーなどで基準にする「その犬種らしい姿」の決まりで、健康のための体重ではありません。同じ犬種でも骨格で理想の体重は変わるので、体型の早見表（BCS）とあわせて見るのが基本です。"),
           ("トイ・プードルやビーグルに体重の数字がないのはなぜですか？", "FCIの犬種標準は、犬種によって体重ではなく体高（肩までの高さ）で決めています。その場合は体重の数字が書かれていません。"),
           ("ミックス犬の理想の体重は？", "親の犬種から決めるのは難しいので、体型が理想の範囲（BCS4〜5）のときの体重を、その子の基準にするのが分かりやすい方法です。健康診断のときに先生と確かめておくと安心です。"),
           ("体重はどのくらいの間隔で量ればいいですか？", "環境省のガイドラインは週に1回ほどを目安にしています。小型犬は抱っこして一緒に乗り、自分の体重を引く方法が使えます。")]
    faq_h, faq_ld = faq(qas)
    body = "\n".join([
        '<p class="intro">日本で登録の多い犬種について、犬種標準（FCI、一部はAKC）にある成犬の体重をまとめました。<br>犬種標準は「その犬種らしい姿」の決まりで、健康のための理想体重とは別のものです。その子の理想は、体型（BCS）とあわせて見てください。</p>',
        sec("犬種別の成犬の体重（犬種標準）", "ジャパンケネルクラブの2025年の登録頭数が多い順に並べています。"),
        '<div class="tablewrap"><table class="bcs brd">\n    <tr><th>犬種</th><td><b>体重（標準）</b></td><td><b>出どころ</b></td></tr>\n%s\n</table></div>' % dtr,
        '<p class="aside">ジャパンケネルクラブ（JKC）はFCIに加盟していて、犬種標準は基本的にFCIのものです。AKCの値はポンドからの換算です。</p>',
        sec("体重の量り方"),
        steps_html(["小型犬は、抱っこして体重計に乗り、自分の体重を引きます（環境省のガイドラインの方法）。",
                    "大きな犬は、動物病院やペットショップの体重計を借りると正確です。",
                    "同じ体重計・同じ時間帯で、週に1回ほど量って、日付と一緒に残します。"]),
        sec("体重と一緒に見たいこと"),
        '<ul class="karte">\n'
        '  <li><div><b>体型（BCS）</b><p>肋骨の触れ方・くびれ・お腹の線。<a href="/inu/bcs/">体型の早見表</a></p></div></li>\n'
        '  <li><div><b>食べた量とカロリー</b><p><a href="/inu/calorie/">カロリー計算</a>で、今のごはんの量の目安を確かめられます。</p></div></li>\n'
        '  <li><div><b>年齢</b><p><a href="/inu/nenrei/">年齢の人間換算</a>。シニアになったら、体重の変化を少しこまめに。</p></div></li>\n'
        '</ul>',
        '<p class="aside">体重を毎日・毎週つけるなら、<a href="/inu/">病気ごとの記録のまとめ</a>にあるアプリや記録表も使えます。</p>',
        sec("よくある質問"), faq_h,
        sources_html([SRC_FCI, SRC_AKC, SRC_JKC_REG, SRC_ENV_BCS]),
        '<p class="disclaimer">このページの数字は、犬種標準に書かれている値です。その子の体重が多いか少ないかを判断するものではありません。体重の増減が気になるときは、記録を持ってかかりつけの獣医さんにご相談ください。</p>'])
    write_page(path, "犬種別の成犬の体重一覧｜トイプードル・チワワ・柴など20犬種の標準体重",
               "日本で登録の多い20犬種（トイ・プードル、チワワ、ミニチュア・ダックスフンド、ポメラニアン、柴など）の成犬の体重を、犬種標準（FCI・AKC）から一覧にしました。体重の量り方と、体型（BCS）との見方も。",
               "犬種別の成犬の体重", "犬種標準にある体重と、量り方", body,
               crumbs=[("犬", "/inu/"), ("犬種別の体重", path)], color="brand", extra_ld=[faq_ld], article=True)


# ---------- SEO第2弾の続き（腎臓の検査値・皮下点滴Q&A・アレルギー29品目・離乳食カレンダー・アレルギー反応の記録） ----------
SRC_IRIS = ("IRIS（国際獣医腎臓病研究グループ）「IRIS Staging System」", "https://www.iris-kidney.com/iris-staging-system",
            "病期分類の考え方、SDMA 14μg/dL、12時間の絶食、筋肉量・脱水・検査機関の違い、再検査の間隔")
SRC_IRIS_POCKET = ("IRIS「IRIS Pocket Guide to CKD」（2026年6月）", "https://www.iris-kidney.com/s/IRIS_Pocket_Guide_to_CKD_June-2026-cn6g.pdf",
                   "猫のステージごとのクレアチニン・SDMA、UPC、血圧の区分、尿比重")
SRC_RI_CAT = ("Peterson ME, et al. J Vet Intern Med 2018（Table 1）", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5787157/",
              "7歳を超える健康な猫206頭の基準範囲（尿素窒素・クレアチニン・SDMA）")
SRC_CORNELL_CKD = ("Cornell Feline Health Center「Chronic Kidney Disease」", "https://www.vet.cornell.edu/node/4058",
                   "BUN・クレアチニン・SDMAが影響を受けるもの、2回の検査、尿検査")
SRC_IDEXX_SDMA = ("IDEXX「Interpreting SDMA Test Results」", "https://www.idexx.com/en/veterinary/reference-laboratories/sdma/increased-sdma",
                  "SDMAの基準範囲（0〜14μg/dL）")
SRC_ZOETIS_FLUID = ("Zoetis Petcare「How to Give Subcutaneous Fluids to Cats at Home」", "https://www.zoetispetcare.com/blog/article/how-to-give-subcutaneous-fluids-cats",
                    "針の向き、流れが止まったとき、袋に印をつける、指示より多く入ったとき")
SRC_CATDOCTOR = ("The Cat Doctor（米国の猫専門病院）「How to Give Sub-Cutaneous Fluids to Your Cat」",
                 "https://assets.ctfassets.net/rt5zmd3ipxai/2DZipFJZC8uXOU2dCY8e5m/dd3514e22f02858706131a0b3af073ad/NVA_-_The_Cat_Doctor_241_-_SubCutaneous-Fluid-Home-Administration.pdf",
                 "一人でするとき、前足やお腹へ下がるふくらみ、入れすぎの注意、刺す場所を変える")
SRC_SAITAMA = ("さいたま市「食物アレルギー緊急時対応マニュアル」", "https://www.city.saitama.lg.jp/003/001/015/005/p040805_d/fil/kinkyutaiou_r8.pdf",
               "症状の重さの区分、5分ごとの観察、少なくとも1時間の観察、安静の体位（監修: さいたま市民医療センター小児科）")
SRC_PORTAL_SYM = ("アレルギーポータル（日本アレルギー学会）「食物アレルギー」", "https://allergyportal.jp/knowledge/food/",
                  "2時間以内、症状の種類と割合、受診で伝えること、自宅で試さない")

KODOMO_REL = {
    "check": ("離乳食の食材チェック表", "/kodomo/rinyushoku/check/", "はじめて食べた日・量・様子。アレルギー表示29品目つき"),
    "tamago": ("離乳食の卵の進め方", "/kodomo/rinyushoku/tamago/", "卵黄から全卵へ。ガイドの目安量と記録表"),
    "foods": ("離乳食 はじめての食材一覧", "/kodomo/rinyushoku/", "35の食材ごとに、いつから・量・表示"),
    "cal": ("離乳食の進め方カレンダー", "/kodomo/rinyushoku/calendar/", "月齢別の早見表と、印刷できる1か月のカレンダー"),
    "hannou": ("離乳食のアレルギー反応と記録", "/kodomo/allergy/hannou/", "出るまでの時間・出る場所・救急車を呼ぶ症状"),
    "hinmoku": ("食物アレルギーの表示品目一覧", "/kodomo/allergy/hinmoku/", "28品目から29品目へ。義務9・推奨20"),
    "hub": ("子どもの食物アレルギーと、おうちの記録", "/kodomo/allergy/", "食べたもの・症状・負荷試験の経過"),
}


def karte(items):
    return '<ul class="karte">\n%s\n</ul>' % "\n".join("  <li><div><b>%s</b><p>%s</p></div></li>" % x for x in items)


def table(head, body_rows, cls=""):
    """先頭の列を見出しにした表。"""
    return ('<div class="tablewrap"><table class="bcs wtab%s">\n    <tr>%s</tr>\n%s\n</table></div>' % (
        cls, "".join("<th>%s</th>" % h for h in head),
        "\n".join("    <tr><th>%s</th>%s</tr>" % (r[0], "".join("<td>%s</td>" % c for c in r[1:])) for r in body_rows)))


def blank_sheet(cols, n, top, legend="", first=None):
    """印刷用の空欄の表。first: 1列目に入れる文字のリスト。"""
    firsts = first or [""] * n
    trs = "\n".join('      <tr><td class="d">%s</td>%s</tr>' % (x, "<td></td>" * (len(cols) - 1)) for x in firsts)
    return "\n".join(['<div class="sheet">', '  <div class="top">%s</div>' % top, "  <table>",
                      "      <tr>%s</tr>" % "".join("<th>%s</th>" % c for c in cols), trs, "  </table>",
                      '  <p class="legend">%s</p>' % legend if legend else "", "</div>"])


def print_btn(label):
    return '<div class="printbar noprint"><button class="btn" type="button" onclick="window.print()">%s</button></div>' % label


def build_kensachi():
    path = "/neko/jinzo/kensachi/"
    qas = [("クレアチニンが基準範囲の中なら、腎臓は大丈夫ということですか？", "数値ひとつでは決まりません。IRISは、基準範囲の幅が広く、軽い〜中くらいの腎臓病の子が範囲の中に入ることがあると説明しています。範囲の中でも、回を追って上がっていないかを見るために、前回までの数値を並べておくと役立ちます。"),
           ("クレアチニンとSDMAで、ステージが違うときは？", "IRISは、筋肉量などを考えあわせ、2〜4週間後にもう一度検査することをすすめています。どちらで見るかは、獣医さんが全身の状態とあわせて判断します。"),
           ("検査の前は、ごはんを抜くのですか？", "IRISは、クレアチニンは食後に上がることがあるため、できれば12時間の絶食後の採血がよいとしています。ただし、糖尿病の子や食が細い子など、抜かないほうがよい場合があります。自己判断で抜かず、予約のときに病院に聞いてください。"),
           ("病院が変わったら、数値は比べられますか？", "クレアチニンの測り方は検査機関で統一されていないため、同じ検査機関の数値どうしで比べるのが基本です。検査票の写真を残し、どこで測った数値かもメモしておきます。"),
           ("ステージが分かれば、あとどのくらいか分かりますか？", "このページでは扱いません。進み方はその子によって大きく違い、IRISも、高齢の猫にはほとんど進まない子がいると説明しています。")]
    faq_h, faq_ld = faq(qas)
    sheet = blank_sheet(["検査日", "体重", "BUN", "クレアチニン", "SDMA", "リン", "尿比重", "UPC", "血圧", "病院・メモ"], 18,
                        "名前 <span>&nbsp;</span>　　検査機関 <span>&nbsp;</span>", "基準範囲は検査票によって違います。検査票の写真も一緒に残しておくと、あとで確かめられます。")
    body = "\n".join([
        '<div class="noprint">',
        '<p class="intro">猫の血液検査に出てくる<b>BUN・クレアチニン・SDMA</b>について、資料にある基準範囲と、IRIS（国際獣医腎臓病研究グループ）のステージの区分を早見表にしました。検査票を見ながら、次の診察で聞きたいことを整理するために使ってください。</p>',
        sec("基準範囲の例", "7歳を超える健康な猫206頭から出した範囲（2018年の研究）です。"),
        table(["項目", "範囲", "単位"], [("BUN<br><small>尿素窒素</small>", "17〜39", "mg/dL"), ("クレアチニン<br><small>CRE・Cre</small>", "0.8〜2.1", "mg/dL"), ("SDMA", "5〜14", "μg/dL")]),
        '<p class="aside">範囲は検査機関や機械で変わります。<b>手元の検査票に書かれている範囲が優先</b>です。SDMAは、検査会社のIDEXXも0〜14μg/dLを猫の基準範囲としています。</p>',
        sec("IRISのステージ早見表（猫）"),
        table(["ステージ", "クレアチニン<br><small>mg/dL</small>", "SDMA<br><small>μg/dL</small>"],
              [("1", "1.6未満", "18未満"), ("2", "1.6〜2.8", "18〜25"), ("3", "2.9〜5.0", "26〜38"), ("4", "5.0を超える", "38を超える")]),
        '<p class="aside"><b>この表は、診断のための表ではありません。</b>慢性腎臓病と診断されて、状態が落ち着いている子を分けるためのものです。数値がステージ1や2の欄に入っていても、それだけで腎臓病という意味にはなりません。脱水しているときや具合が悪いときの数値も、そのまま当てはめられません。</p>',
        sec("3つの数値の違い"),
        karte([("BUN（尿素窒素）", "たんぱく質が使われたあとの老廃物です。腎臓が働いていても、脱水で上がることがあります（Cornell大学）。"),
               ("クレアチニン", "筋肉から出る老廃物です。脱水で上がるほか、筋肉の量に左右されるので、やせた子では腎臓の働きが落ちていても高く出ないことがあります（Cornell大学）。"),
               ("SDMA", "筋肉の量に左右されにくく、クレアチニンより早く上がることが多い項目です。甲状腺の病気などの影響を受けることがあります（IRIS）。バーマンは、ほかの猫より高めの範囲（3.4〜19.2）が示されています。")]),
        sec("一緒に見る検査"),
        karte([("尿比重", "おしっこの濃さです。IRISの資料では、猫は1.035未満がひとつの目安とされています。点滴のあとは薄く出ます。"),
               ("UPC（尿たんぱく／クレアチニン比）", "猫の区分は、0.2未満・0.2〜0.4・0.4を超える、の3つです。"),
               ("血圧（上の値）", "140未満・140〜159・160〜179・180以上の4つに分けられています。"),
               ("リン・カリウム・赤血球など", "Cornell大学は、腎臓を調べるときに一緒に確認する大切な項目として挙げています。")]),
        sec("1回の数値より、並べて見る"),
        '<p class="intro">Cornell大学は、状態が落ち着いて水分が足りているときに、2週間以内に2回の血液と尿の検査をして判断するのが理想、としています。IRISも、その子のふだんの数値を知っておくと、変化に早く気づけると説明しています。検査のたびに、下の表へ書き足してください。</p>',
        sec("診察で聞いておくと役立つこと"),
        steps_html(["前回と比べて、どの数値がどう変わりましたか。", "今日の数値に、脱水や食事の影響はありそうですか。", "尿検査と血圧は、いつ測るとよいですか。", "次の検査は、いつごろがよいですか。"]),
        "</div>",
        sec("検査値の記録表（印刷用）"), print_btn("検査値の記録表を印刷する（A4）"), sheet,
        '<div class="noprint">',
        sec("スマートフォンで残すなら"),
        appcard('検査の数値をグラフにして、体重や点滴の記録と一緒に先生へ見せるPDFにまとめるなら、<a href="/nyanjin/">にゃん腎ノート</a>があります。'),
        sec("よくある質問"), faq_h,
        sources_html([SRC_IRIS, SRC_IRIS_POCKET, SRC_RI_CAT, SRC_CORNELL_CKD, SRC_IDEXX_SDMA]),
        '<p class="disclaimer">このページは、資料にある範囲と区分の紹介です。数値の良し悪しや病気の判断はしません。検査の結果は、かかりつけの獣医さんの説明をもとにしてください。</p>',
        "</div>"])
    write_page(path, "猫の腎臓の検査値 早見表｜クレアチニン・BUN・SDMAの基準範囲とステージ",
               "猫の血液検査のBUN・クレアチニン・SDMAの基準範囲の例と、IRISのステージ1〜4の区分を早見表に。脱水や筋肉量による数値の変わり方、尿比重・UPC・血圧、診察で聞くこと、印刷できる検査値の記録表つき。",
               "猫の腎臓の検査値 早見表", "クレアチニン・BUN・SDMAを、検査票と見比べる", body,
               crumbs=[("猫", "/neko/"), ("腎臓病", "/neko/jinzo/"), ("検査値の早見表", path)], color="jinzo", extra_ld=[faq_ld], article=True)


def build_tenteki_qa():
    path = "/neko/jinzo/hika-tenteki-qa/"
    qas = [("一人でもできますか？", "The Cat Doctorは、二人のほうが楽だけれど一人でもできる、と説明しています。箱・キャリー・洗面台など、体がおさまる場所を使うと動きにくくなります。先に袋を吊るし、必要なものを手の届くところに並べてから、猫さんを連れてくると慌てません。"),
           ("保定袋は使ったほうがいいですか？", "必須ではありません。毛布で包む、キャリーの中でする、といった方法も紹介されています（Zoetis）。袋を使うなら、病院で教わった刺す場所が開くか、首やお腹がきつくないかを確かめます。嫌がって暴れる子は、無理に続けず病院で相談してください。"),
           ("針は、どちら向きに刺しますか？", "皮膚をつまんで「テント」を作り、その根元に、体と平行に入れると説明されています。下向きには刺しません（Zoetis）。The Cat Doctorは、針先を頭のほうへ向ける方法です。切り口の向きや角度は、病院で見せてもらったとおりにしてください。"),
           ("途中で流れが止まりました。", "針を抜かずに、角度を少しだけ変える（Zoetis）、針を軽く回す、管がつぶれていないか見る（The Cat Doctor）、という方法が紹介されています。それでも流れないときは止めて、入った量を記録し、病院に聞いてください。"),
           ("背中のふくらみが、なかなか消えません。", "やわらかいふくらみは、数時間かけて吸収されると説明されています（International Cat Care）。24時間ほど残る子もいます（The Cat Doctor）。<b>次の点滴の時間になってもまだ残っているときは、入れる前に病院へ連絡</b>してください。"),
           ("前足やお腹に、水がたまったように見えます。", "吸収されるまでのあいだに、前足やお腹のほうへ下がることがある、と説明されています（The Cat Doctor）。硬い・熱い・痛がる、次の点滴の時間まで残る、歩き方や呼吸がおかしい、というときは病院へ連絡してください。"),
           ("指示より多く入れてしまいました。", "様子を見て待たずに、<b>すぐ病院へ電話</b>してください（Zoetis）。入れすぎは心臓や肺の負担になることがあります（The Cat Doctor）。入った量と時刻を伝えます。次の回を自分で減らして調整するのは避けてください。"),
           ("今日は途中までしか入りませんでした。", "入った量をそのまま記録します。足りない分を次の回に足すかどうかは、自分で決めずに病院へ聞いてください。")]
    faq_h, faq_ld = faq(qas)
    faq_open = faq_h.replace("<details>", "<details open>")
    body = "\n".join([
        '<p class="intro">おうちで皮下点滴をしていて困りやすいことを、飼い主向けの資料をもとに8つの質問にまとめました。量・回数・刺す場所は、かかりつけの病院の指示が基本です。</p>',
        '<h2 class="h2s first">すぐ病院に連絡するとき</h2>',  # 目次より前に出す
        karte([("呼吸が速い・苦しそう、口を開けて息をする、ぐったりしている", "点滴の途中なら止めて、すぐ連絡します。夜間なら救急の病院へ。"),
               ("指示より多く入ってしまった", "症状がなくても電話します。"),
               ("ふくらみが硬い・熱い・痛がる", "International Cat Careは、感染の可能性があり、治療が必要になると説明しています。"),
               ("前の点滴のふくらみが、次の時間になっても残っている", "次を入れる前に確認します。"),
               ("輸液がにごっている・色がついている", "使わずに、病院に伝えます。")]),
        sec("困りごとQ&A"), faq_open,
        sec("始める前の準備"),
        steps_html(["輸液がにごっていないか、色がついていないかを見ます。",
                    "ぬるま湯で5〜10分温めます（International Cat Care）。手首に当てて、熱くも冷たくもないくらいに（Zoetis）。",
                    "袋に「始め」と「終わり」の線を書きます。終わりの線で止めれば、入れすぎを防げます（Zoetis）。",
                    "袋を高いところに吊るし、管の空気を抜きます。",
                    "おやつを用意して、猫さんが落ち着いているときに始めます。"]),
        '<p class="aside">使った針は、ふたのできる硬い容器に入れて、動物病院に返します。家庭ごみには出しません。</p>',
        sec("記録しておくこと"),
        '<p class="intro">時刻・入った量・刺した場所・様子の4つがあると、病院に電話したときもすぐ伝えられます。刺す場所を毎回変えているかも確かめられます。</p>',
        cards([("猫の皮下点滴の記録表", "/neko/jinzo/hika-tenteki-kirokuhyo/", "1か月分と、刺した場所のメモ。A4で印刷できます", None)]),
        appcard('点滴の量と刺した場所をスマートフォンで残すなら、<a href="/nyanjin/">にゃん腎ノート</a>があります。'),
        sources_html([SRC_ICC_FLUID, SRC_ZOETIS_FLUID, SRC_CATDOCTOR]),
        '<p class="disclaimer">このページは、飼い主向けの資料の紹介です。量・回数・刺す場所や、続ける・やめるの判断はしません。かならず、かかりつけの獣医さんの指示に従ってください。</p>'])
    write_page(path, "猫の皮下点滴の困りごとQ&A｜一人でする・針の向き・吸収されない・足にたまる",
               "猫の皮下点滴をおうちでしていて困ること。一人でするとき、保定袋、針の向き、途中で止まる、ふくらみが吸収されない、前足にたまる、入れすぎたとき。海外の飼い主向け資料から出典つきで。すぐ病院に連絡する場面も。",
               "猫の皮下点滴の困りごとQ&A", "一人でする・針の向き・ふくらみ・入れすぎ", body,
               crumbs=[("猫", "/neko/"), ("腎臓病", "/neko/jinzo/"), ("皮下点滴の困りごと", path)], color="jinzo", extra_ld=[faq_ld], article=True)


# 表示品目 → (調査での割合 または None, 離乳食のページの slug または None)
HINMOKU_PCT = {"えび": "3.0%", "カシューナッツ": "4.6%", "かに": "0.4%", "くるみ": "15.2%", "小麦": "8.1%", "そば": "1.1%", "卵": "26.7%",
               "乳": "13.4%", "落花生（ピーナッツ）": "7.0%", "いくら": "5.7%", "キウイフルーツ": "1.3%", "大豆": "1.3%", "マカダミアナッツ": "1.1%"}
HINMOKU_LINK = {"えび": [("ebi", "えび")], "小麦": [("udon", "うどん"), ("pan", "パン"), ("ofu", "お麩")], "卵": [("tamago", "卵の進め方"), ("zenran", "全卵")],
                "乳": [("yogurt", "ヨーグルト"), ("gyunyu", "牛乳"), ("cheese", "チーズ")], "落花生（ピーナッツ）": [("peanut", "ピーナッツ")],
                "ごま": [("goma", "ごま")], "さば": [("saba", "さば")], "大豆": [("tofu", "豆腐"), ("tonyu", "豆乳"), ("natto", "納豆"), ("kinako", "きな粉")],
                "鶏肉": [("sasami", "ささみ"), ("toriniku", "鶏ひき肉")], "バナナ": [("banana", "バナナ")]}


def build_hinmoku():
    path = "/kodomo/allergy/hinmoku/"

    def tb(items):
        return table(["品目", "調査での割合", "離乳食のページ"],
                     [(x, HINMOKU_PCT.get(x, "—"), "・".join('<a href="%s">%s</a>' % (food_path(s), n) for s, n in HINMOKU_LINK.get(x, [])) or "—") for x in items])
    qas = [("28品目と29品目、どちらが正しいですか？", "2026年4月からは29品目です（表示義務9・表示推奨20）。それまでは義務8・推奨20の28品目でした。経過措置の2年間は、前の決まりの表示の商品も売られています。"),
           ("29品目を、離乳食で全部試したほうがいいですか？", "その必要はありません。この一覧は加工食品のラベルの決まりで、食べさせる順番や、試すべき食材の一覧ではありません。"),
           ("どの順番で食べさせればいいですか？", "国の「授乳・離乳の支援ガイド」にあるのは、おかゆ→野菜・果物→豆腐・白身魚・固ゆでの卵黄、という流れです。29品目それぞれの順番や時期は、ガイドに書かれていません。"),
           ("ナッツは、いつからですか？", "消費者庁は、硬い豆やナッツ類を5歳以下の子どもに食べさせないよう呼びかけています。のどにつまる事故を防ぐためです。"),
           ("ラベルに書いていなければ、入っていないということですか？", "表示義務の9品目は、包装された加工食品なら必ず書かれます。表示推奨の20品目は任意なので、書かれていないことがあります。必要なときはメーカーに確認します。お店の料理や量り売り、その場で包む総菜には、表示のルールがありません。")]
    faq_h, faq_ld = faq(qas)
    body = "\n".join([
        '<p class="intro">「食物アレルギー28品目」と呼ばれてきた一覧は、<b>2026年4月から29品目</b>になりました。必ず表示される9品目と、表示がすすめられている20品目を、消費者庁の資料をもとに一覧にしました。</p>',
        sec("28品目から29品目へ、変わったところ"),
        karte([("カシューナッツが、推奨から義務へ", "義務は8品目から9品目になりました。"), ("ピスタチオが、新しく推奨へ", "推奨は、カシューナッツが抜けてピスタチオが入り、20品目のままです。"),
               ("経過措置は2年間", "しばらくは、前の決まりの表示の商品も並びます。カシューナッツに注意が必要なお子さんは、とくに気をつけてください。")]),
        sec("表示義務の9品目", "包装された加工食品に、必ず書かれます。"), tb(ALLERGY_MUST),
        sec("表示推奨の20品目", "書くことがすすめられていますが、任意です。"), tb(ALLERGY_REC),
        '<p class="aside">割合は、食べてすぐ症状が出て受診した6,033例の原因の内訳です（令和6年度の報告書、全年齢）。「—」は、消費者庁の資料のグラフに個別の数字がないもの。お子さんがアレルギーになる確率ではありません。</p>',
        sec("ラベルの見かた"),
        karte([("（卵・豚肉を含む）", "原材料ごとに書く、基本の書き方です。"), ("（一部に卵・乳成分・小麦を含む）", "最後にまとめて書く方法です。"),
               ("別の言葉で書かれることも", "「玉子」「たまご」と書いてあれば、「卵を含む」が省かれることがあります。"),
               ("「本品製造工場では〇〇を含む製品を生産しています」", "原材料には使っていないけれど、混ざる可能性をなくせないときの注意書きです。食べてよいかは主治医の先生に確認してください。")]),
        sec("はじめて食べた日を残す"),
        cards([(n, h, t, None) for n, h, t in (KODOMO_REL["check"], KODOMO_REL["foods"])]),
        appcard('食べたもの・症状・預け先に伝えることは、<a href="/arekko/">アレルギーっ子ノート</a>でも残せます。'),
        sec("よくある質問"), faq_h,
        sources_html([SRC_CAA_ALLERGY, SRC_CFA_GUIDE, SRC_CAA_NUTS, SRC_ALLERGY_PORTAL]),
        '<p class="disclaimer">このページは、食品表示の決まりの紹介です。食べてよいかどうかの判断はしません。食物アレルギーと診断されている・疑われている場合は、主治医の先生の指示に従ってください。</p>'])
    write_page(path, "食物アレルギー28品目の一覧｜2026年4月から29品目（義務9・推奨20）",
               "食物アレルギーの表示品目の一覧。28品目は2026年4月から29品目になり、表示義務は9品目（カシューナッツが追加）、表示推奨は20品目（ピスタチオが追加）に。原因の割合、ラベルの見かた、離乳食で食べる順番との関係も。",
               "食物アレルギーの表示品目一覧", "28品目から、29品目へ（2026年4月）", body,
               crumbs=[("子ども", "/kodomo/"), ("食物アレルギー", "/kodomo/allergy/"), ("表示品目一覧", path)], color="allergy", extra_ld=[faq_ld], article=True,
               related=[KODOMO_REL[k] for k in ("check", "hannou", "cal", "hub")])


CALENDAR_JS = """<script>
(function(){
  var f=document.getElementById('rcalc'), out=document.getElementById('rout');
  function add(y,m,d,n){var last=new Date(y,m+n+1,0).getDate(); return new Date(y,m+n,Math.min(d,last));}
  function s(x){return x.getFullYear()+'年'+(x.getMonth()+1)+'月'+x.getDate()+'日';}
  f.addEventListener('submit',function(e){e.preventDefault();
    var p=document.getElementById('rb').value.split('-').map(Number);
    if(p.length!==3||!p[0]){out.textContent='生まれた日を入れてください。';out.hidden=false;return;}
    var r=[['初期（5〜6か月ごろ）',5],['中期（7〜8か月ごろ）',7],['後期（9〜11か月ごろ）',9],['完了期（12〜18か月ごろ）',12]];
    out.innerHTML=r.map(function(x){return x[0]+' <strong>'+s(add(p[0],p[1]-1,p[2],x[1]))+'</strong> ごろから';}).join('<br>');
    if(window.gtag)gtag('event','tool_use',{tool:'rinyushoku_calendar'});
    out.hidden=false;});
})();
</script>"""


def build_calendar():
    path = "/kodomo/rinyushoku/calendar/"
    A = GUIDE_AMT
    qas = [("1か月目は、何日目に何を食べさせればいいですか？", "国のガイドに、日ごとの決まりはありません。書かれているのは、おかゆから始めて1さじずつ、慣れたら野菜・果物、さらに慣れたら豆腐・白身魚・固ゆでの卵黄、という順番です。お子さんの様子にあわせて、下の空欄のカレンダーに書き込んで使ってください。"),
           ("2か月目になったら、2回食にするのですか？", "ガイドの目安は、離乳初期（5〜6か月ごろ）が1日1回、離乳中期（7〜8か月ごろ）が1日2回です。「始めてから何日」ではなく、月齢と食べる様子で書かれています。"),
           ("予定どおりに進みません。", "ガイドは、月齢も量もあくまで目安で、画一的な進め方にならないように、としています。体重の増え方が気になるときは、健診や保健センター、かかりつけの先生に相談してください。"),
           ("早産で生まれた場合も、生まれた日で数えますか？", "始める時期を修正月齢で考えることがあるので、主治医の先生に確認してください。このページの計算は、生まれた日から数えています。"),
           ("はちみつは、いつからですか？", "1歳を過ぎるまでは与えません。乳児ボツリヌス症の危険があるためです。はちみつ入りの食品や飲みものも同じです。"),
           ("アレルギーが心配なので、ゆっくり始めたほうがいいですか？", "ガイドには、始める時期を遅らせても食物アレルギーの予防になるという科学的な根拠はない、と書かれています。湿疹がある・食物アレルギーと診断されている場合は、医師の指示のもとで進めます。")]
    faq_h, faq_ld = faq(qas)
    sheet = blank_sheet(["日", "日付", "食べたもの", "はじめての食材", "量", "様子・気になったこと"], 31, "名前 <span>&nbsp;</span>　　離乳食 <span style=\"min-width:50px\">&nbsp;</span> か月目",
                        "順番の目安: おかゆ → 野菜・果物 → 豆腐・白身魚・固ゆでの卵黄。新しい食材は1さじずつ。はちみつは1歳を過ぎるまで与えません。", [str(i) for i in range(1, 32)])
    stages = ["", "初期<br><small>5〜6か月ごろ</small>", "中期<br><small>7〜8か月ごろ</small>", "後期<br><small>9〜11か月ごろ</small>", "完了期<br><small>12〜18か月ごろ</small>"]
    body = "\n".join([
        '<div class="noprint">',
        '<p class="intro">離乳食の回数・固さ・量の目安を、こども家庭庁「授乳・離乳の支援ガイド」から月齢別の早見表にしました。1か月目・2か月目に使える、書き込み式のカレンダー（A4）もあります。</p>',
        sec("月齢別の早見表"),
        table(stages, [("食事の回数", "1日1回", "1日2回", "1日3回", "1日3回<br><small>必要に応じて補食1〜2回</small>"),
                       ("固さ", "なめらかにすりつぶす", "舌でつぶせる", "歯ぐきでつぶせる", "歯ぐきで噛める"),
                       ("穀類", "つぶしがゆ 1さじから") + A["grain"][1:], ("野菜・果物", "慣れてきたら") + A["veg"][1:],
                       ("魚 または 肉", "白身魚を試す") + A["fish"][1:], ("または 豆腐", "つぶして試す") + A["tofu"][1:],
                       ("または 卵", "固ゆでの卵黄を試す") + A["egg"][1:], ("または 乳製品", "—") + A["milk"][1:],
                       ("母乳・ミルク", "欲しがるだけ", "食後のほか、母乳は欲しがるだけ、ミルクは1日3回ほど", "食後のほか、母乳は欲しがるだけ、ミルクは1日2回ほど", "進み具合に応じて")], " side wide5"),
        '<p class="aside">量は1回あたり。魚・肉・豆腐・卵・乳製品は、そのうち1つを使う場合の量です。ガイドは「あくまでも目安」とし、食欲や成長に応じて調整するとしています。</p>',
        sec("うちの子は、いつから？"),
        '<form id="rcalc" class="calc"><label>生まれた日<span><input id="rb" type="date" style="width:11em"></span></label>'
        '<button class="btn" type="submit">時期の目安を出す</button><p id="rout" class="calc-out" role="status" hidden></p>'
        '<p class="aside">入れた日付はこのページから送られず、保存もされません。</p></form>',
        sec("始めてよいサイン"),
        karte([("首がすわり、寝返りができ、5秒以上座れる", "体を支えて食べる準備ができてきた目安です。"), ("スプーンを口に入れても、舌で押し出すことが減った", "赤ちゃんの反射が弱まってきた合図です。"),
               ("食べものに興味を示す", "家族の食事をじっと見る、口を動かす、など。")]),
        sec("食材を増やす順番"),
        steps_html(["<b>おかゆ（米）</b>から。なめらかにすりつぶして、1さじずつ。", "慣れてきたら、じゃがいもやにんじんなどの<b>野菜、果物</b>。", "さらに慣れたら、<b>豆腐・白身魚・固ゆでの卵黄</b>。",
                    "離乳が進んだら、魚は赤身・青皮魚へ、卵は全卵へ。脂肪の少ない肉、豆類、海藻、ヨーグルトやチーズも。"]),
        '<p class="aside">牛乳を飲みものとして与えるのは、1歳を過ぎてからが望ましいとされています。食材ごとの説明は<a href="/kodomo/rinyushoku/">はじめての食材一覧</a>へ。</p>',
        "</div>",
        sec("1か月のカレンダー（印刷用）"), print_btn("離乳食カレンダーを印刷する（A4・1か月分）"), sheet,
        '<div class="noprint">',
        sec("スマートフォンで残すなら"), appcard('食べたものや気になった症状は、<a href="/arekko/">アレルギーっ子ノート</a>でも残せます。'),
        sec("よくある質問"), faq_h, sources_html([SRC_CFA_GUIDE]),
        '<p class="disclaimer">このページは、国のガイドにある目安の紹介です。お子さんごとの時期や量の判断はしません。湿疹がある・食物アレルギーと診断されている・成長が気になる場合は、主治医の先生に相談してください。</p>',
        "</div>"])
    write_page(path, "離乳食の進め方カレンダー｜月齢別の早見表と1か月の記録表（印刷用）",
               "離乳食の進め方を月齢別の早見表に。回数・固さ・1回の量の目安を、こども家庭庁「授乳・離乳の支援ガイド」から。生まれた日から初期・中期・後期の時期を出す計算と、1か月目・2か月目に使える書き込み式カレンダー（A4）つき。",
               "離乳食の進め方カレンダー", "月齢別の早見表と、書き込める1か月分", body,
               crumbs=[("子ども", "/kodomo/"), ("離乳食 はじめての食材", "/kodomo/rinyushoku/"), ("進め方カレンダー", path)], color="allergy", extra_ld=[faq_ld],
               scripts=CALENDAR_JS, article=True, related=[KODOMO_REL[k] for k in ("check", "foods", "tamago", "hannou")])


def build_hannou():
    path = "/kodomo/allergy/hannou/"
    qas = [("アレルギー反応は、食べて何時間後に出ますか？", "ほとんどは、食べてから2時間以内です（アレルギーポータル）。ただし、赤ちゃんには、食後数時間たってから激しくくり返し吐くタイプもあります。牛乳（ミルク）と卵黄が多い原因です。時間がたっていても、くり返し吐く・ぐったりしているときは、すぐに受診してください。"),
           ("口のまわりだけ赤いのも、アレルギーですか？", "見た目だけでは区別できません。それ以上食べさせず、広がらないか、ほかの症状が出ないかを見ます。写真と時刻を残し、次に同じものを食べさせる前に受診して相談してください。"),
           ("症状が消えました。もう一度、少しだけ試していいですか？", "自宅で試すのは避けてください。アレルギーポータルは、医師の指示なく、疑われる食べものを自宅で試すのは非常に危険、としています。"),
           ("血液検査で陽性なら、食べられないのですか？", "陽性というだけでは、食物アレルギーの診断にはなりません。食べたときに症状が出るかどうかが大切で、病院で食べて確かめる検査（食物経口負荷試験）をすることがあります。"),
           ("受診のとき、何を伝えればいいですか？", "何を・どれくらい食べて・何分後に・どんな症状が出たか、の4つです。下の記録表と写真、食べたものの原材料の表示があると伝わりやすくなります。")]
    faq_h, faq_ld = faq(qas)
    sheet = blank_sheet(["食べてから", "時刻", "皮ふ（場所・広がり）", "せき・呼吸", "吐く・お腹", "きげん・元気", "写真"], 0,
                        "".join('<div>%s <span style="min-width:%dpx">&nbsp;</span></div>' % x for x in (("名前", 130), ("日付", 90), ("食べたもの", 170), ("量", 80), ("食べた時刻", 80), ("症状が出た時刻", 80))),
                        "気づいたら5分ごとに見ます。息が苦しそう・ぐったり・くり返し吐く・唇が青白い → すぐ119番。飲ませた薬と時刻 <span>&nbsp;</span>",
                        ["　分"] * 20)
    body = "\n".join([
        '<div class="noprint">',
        '<h2 class="h2s first">すぐに119番へ電話する症状</h2>',  # 目次より前に出す
        '<p class="intro"><b>次のうち1つでもあれば、すぐに救急車を呼びます。</b>エピペンやネフィーを処方されているお子さんは、ただちに使います。迷ったときも同じです。</p>',
        karte([("全身", "ぐったりしている／意識がもうろうとしている／尿や便をもらす／唇や爪が青白い／脈が触れにくい"),
               ("呼吸", "息がしにくい／ゼーゼーする／声がかすれる／犬が吠えるような咳／強い咳が続く／のどや胸がしめつけられる"),
               ("お腹", "くり返し吐き続ける／がまんできない強い腹痛が続く")]),
        '<p class="aside">待つあいだは、立たせたり歩かせたりしません。ぐったりしていたら仰向けで足を15〜30cm高く、吐きそうなら横向き、息が苦しくて仰向けになれなければ上半身を起こします。</p>',
        sec("すぐに受診する症状・目を離さず見る症状", "さいたま市の緊急時対応マニュアル（小児科医の監修）の区分です。"),
        table(["", "すぐ受診（1つでも）", "目を離さず観察"],
              [("皮ふ", "強いかゆみ／全身に広がるじんましん／全身が真っ赤", "軽いかゆみ／数個のじんましん／部分的な赤み"),
               ("目・口・顔", "顔全体の腫れ／まぶたの腫れ", "目のかゆみ・充血／口の中の違和感・唇の腫れ／くしゃみ・鼻水・鼻づまり"),
               ("呼吸", "数回の軽い咳", "—"), ("お腹", "中くらいの腹痛／1〜2回の嘔吐・下痢", "軽い腹痛")], " side"),
        '<p class="aside">軽い症状でも、<b>少なくとも1時間は、5分ごとに</b>様子を見ます。広がる・増える・急に進むときは、ひとつ上の対応へ。赤ちゃんは自分で伝えられないので、迷ったら受診してください。受診を迷うときの電話相談は、こども医療でんわ相談 <b>#8000</b>（つながる時間は都道府県で違います）。</p>',
        sec("出るまでの時間と、出る場所"),
        karte([("時間は、ほとんどが2時間以内", "アレルギーポータルは、ほとんどを占める「即時型」では、食べて2時間以内に症状が出ると説明しています。"),
               ("いちばん多いのは皮ふ", "およそ90%に皮ふの症状（赤み・じんましん・かゆみ）、およそ30%に呼吸器や粘膜の症状が出ます。"),
               ("皮ふに出ないこともある", "吐く・咳だけのこともあります。皮ふだけを見て安心しないようにします。")]),
        sec("記録の残し方"),
        steps_html(["症状に気づいたら、それ以上食べさせません。まず、上の119番の症状がないかを見ます。", "<b>食べた時刻と、症状が出た時刻</b>をメモします。", "<b>写真や動画</b>を撮ります。赤みは、受診するころには消えていることがあります。",
                    "食べたものの<b>量と、原材料の表示</b>を残します。"]),
        "</div>",
        sec("症状の記録表（印刷用）"), print_btn("症状の記録表を印刷する（A4）"), sheet,
        '<div class="noprint">',
        '<p class="aside">記録より、お子さんのそばにいることと、救急車を呼ぶことが先です。書けるときに書けば十分です。</p>',
        sec("スマートフォンで残すなら"), appcard('症状の写真と時刻、食べたものをまとめて残すなら、<a href="/arekko/">アレルギーっ子ノート</a>があります。'),
        sec("よくある質問"), faq_h, sources_html([SRC_SAITAMA, SRC_PORTAL_SYM, SRC_CFA_GUIDE]),
        '<p class="disclaimer">このページは、公的な資料の紹介と、記録の残し方です。症状の診断はしません。主治医の先生から対応の指示を受けている場合は、その指示に従ってください。</p>',
        "</div>"])
    write_page(path, "離乳食のアレルギー反応は何時間後？出る場所・救急の目安と記録表",
               "離乳食のアレルギー反応は、ほとんどが食べて2時間以内。すぐ119番へ電話する症状、受診する症状、目を離さず見る症状を、公的なマニュアルから一覧に。口のまわりの赤み、受診で伝える4つのこと、印刷できる症状の記録表つき。",
               "離乳食のアレルギー反応と記録", "出るまでの時間・出る場所・救急の目安", body,
               crumbs=[("子ども", "/kodomo/"), ("食物アレルギー", "/kodomo/allergy/"), ("アレルギー反応と記録", path)], color="allergy", extra_ld=[faq_ld], article=True,
               related=[KODOMO_REL[k] for k in ("check", "hinmoku", "cal", "hub")])


# ---------- 犬の薬の飲ませ方・犬のてんかん発作の記録表 ----------
SRC_CORNELL_DOGMED = ("Cornell University College of Veterinary Medicine「Giving Your Dog Oral Medications」",
                      "https://www.vet.cornell.edu/hospitals/pharmacy/consumer-clinical-care-guidelines-animals/giving-your-dog-oral-medications",
                      "準備、おやつで包む、錠剤の入れ方、液体は頭を上げずに少しずつ")
SRC_WSU_DOGMED = ("Washington State University Veterinary Teaching Hospital「Giving oral medications to your dog」",
                  "https://hospital.vetmed.wsu.edu/2022/01/12/giving-oral-medications-to-your-dog/",
                  "薬なしのおやつで試す、かまれない工夫、投薬器、液体が気管に入る危険")
SRC_CORNELL_IE = ("Cornell Riney Canine Health Center「Idiopathic epilepsy in dogs」",
                  "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-topics/idiopathic-epilepsy-dogs",
                  "5分を超える発作・24時間に複数回は救急、発作の前・最中・あとの様子、記録すること")
SRC_CORNELL_SZ = ("Cornell Riney Canine Health Center「Managing seizures」",
                  "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-topics/managing-seizures",
                  "まわりの安全、口に近づかない、時間を計る、部分的な発作の例")
SRC_TAMU_SZ = ("Texas A&M University「What To Do If A Pet Is Having A Seizure」", "https://vetmed.tamu.edu/news/pet-talk/pet-seizure/",
               "3分を超える・続けて起きる・中毒の疑いは連絡、直前にしていたことを残す")
SRC_IVETF = ("IVETF（国際獣医てんかん特別委員会）consensus report. BMC Vet Res 2015", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4552272/",
             "発作重積・群発発作の定義、前ぶれと発作のあとの様子")


SRC_ICC_SZ = ("International Cat Care「Seizures in cats」", "https://icatcare.org/articles/seizures-in-cats",
              "発作の様子（全身・一部）、前後の様子、1〜3分でおさまることが多い、5分を超える・何度も続くときはすぐ連絡、記録と動画")
SRC_TAMU_SZ_CAT = ("Texas A&M University「What To Do If A Pet Is Having A Seizure」", "https://vetmed.tamu.edu/news/pet-talk/pet-seizure/",
                   "けがをしないよう見守る、動かすときは気をつける、直前にしていたことを残す")


def build_inu_kusuri():
    path = "/inu/kusuri/"
    qas = [("薬だけ、上手に残します。", "先に薬の入っていないおやつをあげて、かまずに飲み込むかを見ます（ワシントン州立大学）。かむ子は、中の薬に気づきやすくなります。おやつを小さくする、別のおやつに替えるなどを試し、難しければ直接飲ませる方法か、薬の形を病院で相談します。"),
           ("チーズで包んでもいいですか？", "チーズと合わない薬もあるので、先に獣医師や薬剤師に確認するようCornell大学の資料にあります。心臓や腎臓の病気がある子は、塩分についても聞いておくと安心です。"),
           ("砕いて、ごはんに混ぜてもいいですか？", "砕くと効き方が変わる薬や、空腹で飲ませる薬があります。形を変える前に、必ず病院に確認してください。"),
           ("飲ませた直後に吐きました。もう一度あげますか？", "自己判断で追加せず、病院に電話してください。飲ませた時刻、吐いた時刻、薬が出てきたかを伝えます。"),
           ("飲ませ忘れました。", "次にどうするかは薬によって違います。2回分をまとめてあげずに、病院に確認してください。"),
           ("うなったり、かもうとしたりします。", "無理に続けないでください。けがにつながります。薬の形や回数を変えられないか、病院で相談しましょう。")]
    faq_h, faq_ld = faq(qas)
    body = "\n".join([
        '<div class="noprint">',
        '<p class="intro">わんちゃんに薬を飲ませる方法を、大学の動物病院の飼い主向け資料をもとにまとめました。おやつで包む方法から始めて、難しいときは直接飲ませます。飲めたかを残すチェック表も印刷できます。</p>',
        guide_html([
            ("処方のときに聞いておくこと", [("ごはんと一緒か、空腹のときか", "薬によって決まっていることがあります。"), ("割る・砕く・おやつで包むのはよいか", "チーズなど、食べ物との組み合わせも確認します。"),
                                 ("飲ませ忘れたとき、吐いたときはどうするか", "薬ごとに違うので、先に聞いて薬の袋に書いておきます。")]),
            ("おやつで包んで飲ませる", steps_html(["<b>まず、薬なしのおやつを1つ。</b>喜んで食べるか、かまずに飲み込むかを見ます。", "薬を、缶詰フードやパン、肉などの小さなかたまりの真ん中に入れます。", "飲み込んだのを見届けます。口の横や床に落ちていないかも確かめます。"])),
            ("錠剤を直接飲ませる", steps_html(["薬を全部用意してから、明るい声で呼びます。", "部屋の角におしりを向けて、後ろに下がれないようにします。", "上からマズル（鼻先）を持ち、あごが少し上を向くように、そっと頭を傾けます。",
                                      "上くちびるを歯にかぶせるように持つと、かまれにくくなります。もう片方の手で、下の前歯を押して口を開けます。", "舌の奥のほうへ、すばやく薬を置きます。手を奥まで入れすぎると、むせることがあります。",
                                      "頭を戻して口を閉じ、のどをなでるか、鼻先に軽く息を吹きかけます。", "たくさんほめて、ごほうびを。"])),
            ("液体の薬は、頭を上げない", steps_html(["<b>あごを上に向けません。</b>液体は、錠剤より気管に入りやすいためです。", "シリンジの先を、口の横の、歯とほおのあいだに入れます。", "少しずつ入れて、飲み込むのを待ってから続けます。"])),
        ]),
        '<p class="aside">口に指を入れずに薬を置ける、投薬器という道具もあります。使い方は病院で見せてもらうと確実です。</p>',
        "</div>",
        sec("投薬チェック表（印刷用）"),
        sheet_html([("薬1", 2), ("薬2", 2), ("薬3", 2), ("", 1)], ["朝", "夜"] * 3 + ["吐いた・様子・メモ"],
                   "薬1 <span>&nbsp;</span>　薬2 <span>&nbsp;</span>　薬3 <span>&nbsp;</span>（名前と量は処方どおりに）　印: ○飲めた ×飲めなかった △半分くらい", label="投薬チェック表を印刷する（A4・1か月分）"),
        '<div class="noprint">',
        sec("アプリで記録する"), appcard('心臓のお薬を飲んでいるわんちゃんには、お薬・呼吸数・咳・体重をまとめて残せる <a href="/wanshin/">わん心ノート</a> があります。'),
        sec("よくある質問"), faq_h, sources_html([SRC_CORNELL_DOGMED, SRC_WSU_DOGMED]),
        '<p class="disclaimer">このページは、飼い主向けの資料をもとにした飲ませ方の紹介です。薬の種類・量・回数の判断はしません。かならず、かかりつけの獣医さんの指示に従ってください。</p>', "</div>"])
    write_page(path, "犬の薬の飲ませ方｜錠剤・液体のコツと投薬チェック表（印刷用）",
               "犬に錠剤・液体の薬を飲ませる方法を、大学の動物病院の資料をもとにまとめました。おやつで包むコツ、薬だけ残すとき、直接飲ませる手順、液体は頭を上げない理由、吐いたとき。投薬チェック表（A4・無料）つき。",
               "犬の薬の飲ませ方と、投薬チェック表", "おやつで包む・直接飲ませる・液体の薬", body,
               crumbs=[("犬", "/inu/"), ("薬の飲ませ方", path)], color="shinzo", extra_ld=[faq_ld], article=True)


TENKAN_COLS = ["日付", "始まった時刻", "続いた時間", "意識", "体の動き（全身・一部）", "尿・便", "直前の様子", "戻るまでの時間・様子", "その日の薬の時刻", "動画"]
TENKAN_TOP = "".join('<div>%s <span style="min-width:%dpx">&nbsp;</span></div>' % x for x in (("名前", 130), ("今の薬と量", 220), ("病院の電話", 130), ("夜間の病院", 130)))


# ---- 体温・おしっこ・心拍数・咳・腎臓病のごはん（2026-12-19 追加） ----
SRC_MERCK_TEMP = ("Merck Veterinary Manual「Normal Rectal Temperature Ranges」", "https://www.merckvetmanual.com/special-subjects/reference-guides/normal-rectal-temperature-ranges",
                  "直腸で測った体温の範囲（猫38.1〜39.2℃、犬37.5〜39.2℃）")
SRC_MERCK_FEVER_DOG = ("Merck Veterinary Manual（飼い主向け）「Fever of Unknown Origin in Dogs」", "https://www.merckvetmanual.com/dog-owners/metabolic-disorders-of-dogs/fever-of-unknown-origin-in-dogs",
                       "発熱のときの体温の範囲、41.1℃以上は危険な高さ")
SRC_MERCK_FEVER_CAT = ("Merck Veterinary Manual（飼い主向け）「Fever of Unknown Origin in Cats」", "https://www.merckvetmanual.com/cat-owners/metabolic-disorders-of-cats/fever-of-unknown-origin-in-cats",
                       "発熱のときの体温の範囲、41.1℃以上は危険な高さ")
SRC_MERCK_FEVER_PRO = ("Merck Veterinary Manual「Fever of Unknown Origin in Animals」", "https://www.merckvetmanual.com/metabolic-disorders/fever-of-unknown-origin/fever-of-unknown-origin-in-animals",
                       "熱中症・運動・けいれんなど、病気の発熱ではない体温の上昇")
SRC_PENN_FIRSTAID = ("University of Pennsylvania School of Veterinary Medicine「Small Animal First Aid Tips」", "https://www.vet.upenn.edu/wp-content/uploads/2026/03/Penn-Vet-Small-Animal-First-Aid-Tip-Sheet.pdf",
                     "直腸・耳での測り方、潤滑剤、嫌がる子には無理をしない、人の薬は中毒の原因")
SRC_WSU_CAT = ("Washington State University Extension「4-H Cat Project Unit 2」", "https://wpcdn.web.wsu.edu/wp-ecommerce/uploads/sites/2/product-3209-sku-EM4900E.pdf",
               "猫は2人で測る、入れる深さは約1インチ（約2.5cm）")
SRC_AMC_TEMP = ("Animal Medical Center（ニューヨークの非営利の動物病院）「Taking Your Pet's Temperature」", "https://www.amcny.org/taking-your-pets-temperature",
                "耳の体温計・わきの下で測るときの注意")
SRC_UCD_VITALS = ("University of California, Davis 獣医学部 California Veterinary Emergency Team「Normal Vital Signs」（2024年4月）",
                  "https://cvet.vetmed.ucdavis.edu/sites/g/files/dgvnsk13661/files/inline-files/CVET%20Vital%20Signs%2004_2024%20(1).pdf",
                  "体温の範囲（犬100.0〜102.8°F、猫100.0〜102.5°F）")
SRC_CORNELL_HEAT = ("Cornell Riney Canine Health Center「Heatstroke: A medical emergency」",
                    "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-information/heatstroke-medical-emergency",
                    "犬の体温の範囲、熱中症は105°F（約40.6℃）以上、すぐ冷やして病院へ")
SRC_ENV_HEAT = ("環境省 熱中症予防情報サイト掲載「ペットの熱中症と対策」（平成31年度熱中症対策シンポジウム資料）", "https://www.wbgt.env.go.jp/pdf/sympo/20190602_5.pdf",
                "体温が40℃を超えると熱中症の危険、病院に連絡して体を冷やす")
SRC_AAFP_BEHAV = ("AAFP（全米猫獣医師協会）「Feline Behavior Guidelines」（2004年）", "https://catvets.com/wp-content/uploads/2024/01/FelineBehaviorGLS.pdf",
                  "猫のおしっこは平均1日2回（±2）・うんちは1回、トイレの数と掃除の回数")
SRC_MERCK_URINE = ("Merck Veterinary Manual「Urine Volume and Specific Gravity」", "https://www.merckvetmanual.com/multimedia/table/urine-volume-and-specific-gravity",
                   "1日の尿量（猫10〜20mL/kg、犬20〜100mL/kg）")
SRC_TVP_PUPD = ("Schmid SM. A Stepwise Diagnostic Approach to Polyuria and Polydipsia. Today's Veterinary Practice", "https://todaysveterinarypractice.com/internal-medicine/companion-animal-polyuria-and-polydipsia/",
                "多尿は1日50mL/kgを超える尿量、多い原因の病気")
SRC_CORNELL_FLUTD = ("Cornell Feline Health Center「Feline Lower Urinary Tract Disease」",
                     "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/feline-lower-urinary-tract-disease",
                     "おしっこの変化のサイン、尿道の詰まりは緊急、オスに多い、トイレの数")
SRC_CORNELL_SOIL = ("Cornell Feline Health Center「Feline Behavior Problems: House Soiling」",
                    "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/feline-behavior-problems-house-soiling",
                    "腎臓・甲状腺の病気や糖尿病でおしっこが増える、固まりは毎日取る")
SRC_ICC_BLOCK = ("International Cat Care「Urethral obstruction in cats」", "https://icatcare.org/articles/urethral-obstruction-in-cats", "尿道の詰まりのサイン、すぐ病院へ")
SRC_MERCK_UE_CAT = ("Merck Veterinary Manual（飼い主向け）「Urinary Emergencies in Cats」", "https://www.merckvetmanual.com/cat-owners/kidney-and-urinary-tract-disorders-of-cats/urinary-emergencies-in-cats",
                    "詰まったときの様子、すぐ獣医師に連絡")
SRC_MERCK_UE_DOG = ("Merck Veterinary Manual（飼い主向け）「Urinary Emergencies in Dogs」", "https://www.merckvetmanual.com/dog-owners/kidney-and-urinary-tract-disorders-of-dogs/urinary-emergencies-in-dogs",
                    "おしっこが出ないときの様子、すぐ救急へ")
SRC_OSU_DOG = ("Ohio State University Indoor Pet Initiative「Housetraining」", "https://indoorpet.osu.edu/dogs/puppy/housetraining-dogs",
               "成犬は約4時間ごとに外へ出る機会を、子犬は月齢×1時間が目安")
SRC_CORNELL_PUPD = ("Cornell Riney Canine Health Center「Canine Polyuria and Polydipsia (PU/PD)」（2024年4月）", "https://riney.vet.cornell.edu/member-benefits-health-tips/polyuria-polydipsia-april-2024",
                    "犬の飲水量の目安、多い原因の病気、受診まで水を制限しない")
SRC_CORNELL_UTI = ("Cornell Riney Canine Health Center「Urinary tract infections」",
                   "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-topics/urinary-tract-infections",
                   "犬の尿路感染のサイン")
SRC_MERCK_HR = ("Merck Veterinary Manual「Resting Heart Rates」", "https://www.merckvetmanual.com/multimedia/table/resting-heart-rates", "安静時の心拍数（猫120〜140、犬70〜120）")
SRC_MERCK_TRIAGE = ("Merck Veterinary Manual「Parameters to Evaluate During Triage」", "https://www.merckvetmanual.com/multimedia/table/parameters-to-evaluate-during-triage",
                    "診察のときの心拍数（小型犬70〜120、大型犬60〜120、猫150〜220）")
SRC_MERCK_HEART_DOG = ("Merck Veterinary Manual（飼い主向け）「Introduction to Heart and Blood Vessel Disorders in Dogs」",
                       "https://www.merckvetmanual.com/dog-owners/heart-and-blood-vessel-disorders-of-dogs/introduction-to-heart-and-blood-vessel-disorders-in-dogs",
                       "犬は1分間に60〜120回、呼吸に合わせて速さが変わるのは普通、脈は太ももで触れる")
SRC_MERCK_HEART_DX = ("Merck Veterinary Manual「Diagnosis of Heart Disease in Animals」", "https://www.merckvetmanual.com/circulatory-system/diagnosis-of-heart-disease/diagnosis-of-heart-disease-in-animals",
                      "猫は診察室では160〜180回を超えることが多い")
SRC_REDCROSS_DOG = ("American Red Cross「What's a Normal Dog Temperature, Heart and Breathing Rate?」", "https://www.redcross.org/take-a-class/resources/learn-pet-first-aid/dog/normal-temperature-heart-breathing-rate",
                    "体格別の心拍数、心臓の拍動を触る場所")
SRC_REDCROSS_CAT = ("American Red Cross「What's a Normal Cat Temperature, Heart and Breathing Rate?」", "https://www.redcross.org/take-a-class/resources/learn-pet-first-aid/cat/normal-temperature-heart-breathing-rate",
                    "猫の心拍数、胸と内ももで触る場所")
SRC_TUFTS_COUGH = ("Tufts University Cummings School「Coughing」", "https://vet.tufts.edu/foster-hospital-small-animals/specialty-services/cardiology/heartsmart/heart-disease-symptoms/coughing",
                   "咳の原因、動画・時間帯・きっかけ・回数を残す、ひどい咳と呼吸の苦しさは緊急")
SRC_MERCK_HF = ("Merck Veterinary Manual「Heart Failure in Dogs and Cats」", "https://www.merckvetmanual.com/circulatory-system/heart-failure-in-dogs-and-cats/heart-failure-in-dogs-and-cats",
                "咳と心雑音のある犬の多くは心不全ではない、飼い主が寝ているときの呼吸数を数える")
SRC_MERCK_HF_DOG = ("Merck Veterinary Manual（飼い主向け）「Heart Failure in Dogs」", "https://www.merckvetmanual.com/dog-owners/heart-and-blood-vessel-disorders-of-dogs/heart-failure-in-dogs",
                    "うっ血性心不全では、咳止めは一般にすすめられない")
SRC_CORNELL_TRACHEA = ("Cornell Riney Canine Health Center「Tracheal collapse」",
                       "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-topics/tracheal-collapse",
                       "気管虚脱の咳、悪くなるきっかけ、すぐ受診するサイン")
SRC_IRIS_DIET = ("IRIS「Diets for Cats with Chronic Kidney Disease (CKD)」", "https://www.iris-kidney.com/diets-for-cats-with-chronic-kidney-disease-ckd",
                 "療法食の中身、切り替えの進め方、温める、薬を混ぜない、入院中は始めない、栄養の確認項目")
SRC_ICC_CKD = ("International Cat Care「Chronic kidney disease (CKD) in cats」", "https://icatcare.org/articles/chronic-kidney-disease-ckd-in-cats",
               "切り替えは7〜14日以上かけて、食べないときは元のごはんを出して連絡、水の工夫")
SRC_TUFTS_KIDNEY = ("Tufts University Petfoodology「My pet has kidney disease – what kind of diet should I feed?」", "https://sites.tufts.edu/petfoodology/2016/05/03/my-pet-has-kidney-disease-what-kind-of-diet-should-i-feed/",
                    "一般のフードとの違い、腎臓病のときに避けるおやつ（たんぱく質・塩分の多いもの）")


def record_page(path, title, desc, h1, tag, crumbs, color, top, sheet_title, btn, sheet, bottom, qas, sources, disclaimer):
    """読みもの → 印刷用の表 → 読みもの、の順に並べるページ。top / bottom は HTML の部品のリスト。"""
    faq_h, faq_ld = faq(qas)
    body = "\n".join(['<div class="noprint">'] + top + ["</div>", sec(sheet_title), print_btn(btn), sheet, '<div class="noprint">'] + bottom +
                     [sec("よくある質問"), faq_h, sources_html(sources), '<p class="disclaimer">%s</p>' % disclaimer, "</div>"])
    write_page(path, title, desc, h1, tag, body, crumbs=crumbs, color=color, extra_ld=[faq_ld], article=True)


def month_sheet(head_rows, cols, legend):
    """1か月分の表（印刷ボタンなし。ボタンは record_page が出す）。"""
    return sheet_html(head_rows, cols, legend).split("\n", 1)[1]


def build_taion():
    for a in ("neko", "inu"):
        an = ANIMAL[a]
        path = "/%s/taion/" % a
        rng = "38.1〜39.2℃" if a == "neko" else "37.5〜39.2℃"
        merck_fever = SRC_MERCK_FEVER_CAT if a == "neko" else SRC_MERCK_FEVER_DOG
        steps = ["<b>ペット用に分けた、先のやわらかいデジタル体温計</b>を用意します。人と共用にはしません。",
                 "先に、<b>水性の潤滑剤かワセリン</b>を塗ります（Pennsylvania大学）。",
                 ("<b>2人で行います。</b>1人が体を支えて落ち着かせ、もう1人が測ります（Washington州立大学）。" if a == "neko"
                  else "できれば<b>2人で</b>。1人が体を支えて声をかけ、もう1人が測ります。"),
                 "しっぽの付け根を持ち上げ、体温計をまっすぐ、そっと入れます。" + ("猫では約2.5cmが目安とされています（Washington州立大学）。" if a == "neko" else "深さは、体温計の説明書と、かかりつけの獣医さんの指示に合わせます。"),
                 "座りこんだり動いたりしないよう、しっぽを支えたまま（Pennsylvania大学）、体温計の音が鳴るまで待ちます。",
                 "抜いたら数字を読み、時刻と一緒に書きます。体温計は拭いて消毒します。"]
        rows = ([("Merck Veterinary Manual", "38.1〜39.2℃"), ("California大学Davis校", "37.8〜39.2℃<br><small>100.0〜102.5°F</small>")] if a == "neko" else
                [("Merck Veterinary Manual", "37.5〜39.2℃"), ("Cornell大学", "38.1〜39.2℃<br><small>100.5〜102.5°F</small>"), ("California大学Davis校", "37.8〜39.3℃<br><small>100.0〜102.8°F</small>")])
        heat = ("Cornell大学は、犬の熱中症を体温が約40.6℃（105°F）以上に上がった状態とし、すぐに体を冷やして動物病院で治療を受けるよう書いています。" if a == "inu"
                else "暑い場所にいて体温が上がるのは、病気の発熱とは別のものです（Merck Veterinary Manual）。")
        top = [
            '<p class="intro">%sの体温について、資料にある<b>ふだんの範囲</b>と、<b>おうちでの測り方</b>をまとめました。下に、印刷できる体温の記録表があります。</p>' % an,
            sec("%sの体温の範囲" % an, "おしり（直腸）で測った体温です。"),
            table(["資料", "範囲"], rows, " stg"),
            '<p class="aside">資料によって少し幅があります。<b>その子のふだんの体温</b>を、元気なときに何回か測って知っておくと、変化に気づきやすくなります。</p>',
            sec("高いとき・低いとき"),
            karte([("発熱", "Merck Veterinary Manualは、本当の発熱の多くは39.5〜41.1℃の範囲で、41.1℃以上は危険な高さとしています。"),
                   ("熱中症", heat + "環境省のシンポジウム資料でも、体温が40℃を超えると熱中症の危険があるとされています。"),
                   ("病気ではなくても上がるとき", "運動のあとや暑い場所では、体温が上がります（Merck Veterinary Manual）。落ち着いてから測りなおします。"),
                   ("低いとき", "何℃から受診、という数字を示した資料は見つけられませんでした。ふだんより低く、元気がない・体が冷たいときは、病院に連絡してください。")]),
            '<p class="aside">体温の数字だけで、病気かどうかは分かりません。元気や食欲がない、呼吸が苦しそうなど、<b>様子がおかしいときは、体温が範囲の中でも</b>かかりつけの獣医さんに相談してください。</p>',
            sec("おうちでの測り方（おしりで測る）"),
            steps_html(steps),
            '<p class="aside"><b>嫌がる子には、無理に測りません。</b>Pennsylvania大学の資料も、嫌がる場合は行わないよう書いています。測り方は、一度かかりつけで教わっておくと安心です。</p>',
            sec("耳やわきの下で測るとき"),
            karte([("耳の体温計", "Pennsylvania大学の資料には、耳で測る方法も載っています。ただしAnimal Medical Centerは、耳の体温計の数字はおしりで測った体温と一致しないことがあり、人の子ども用の耳体温計は使わないよう書いています。"),
                   ("わきの下", "Animal Medical Centerは、わきの下で測る方法は、くり返し測っても同じ結果になりにくいとしています。"),
                   ("同じ方法で続ける", "測る場所が変わると数字が変わります。記録には、どこで測ったかも書いておきます。")]),
            sec("気をつけること"),
            karte([("人の解熱剤は飲ませない", "Pennsylvania大学は、人の薬（解熱鎮痛薬など）を、ペットによくある中毒の原因に挙げています。"),
                   ("測る時間帯をそろえる", "遊んだあとや暑い日は変わります。同じ条件で測ると比べやすくなります。")]),
        ]
        sheet = blank_sheet(["日付", "時刻", "体温（℃）", "測った場所<br><small>おしり・耳</small>", "元気・食欲", "気づいたこと"], 20,
                            "名前 <span>&nbsp;</span>　　ふだんの体温 <span>&nbsp;</span> ℃", "元気・食欲は ○ △ ×。運動のあと・暑い日など、いつもと条件が違うときはメモに。")
        bottom = [sec("スマートフォンで残すなら"),
                  appcard(('体重・ごはん・お薬と一緒に毎日の様子を残すなら、猫の腎臓病の記録アプリ <a href="/nyanjin/">にゃん腎ノート</a> があります。<br><a href="/neko/">猫の持病と、おうちの記録へ</a>' if a == "neko" else
                           '寝ているときの呼吸数・お薬・咳と一緒に毎日の様子を残すなら、犬の心臓病の記録アプリ <a href="/wanshin/">わん心ノート</a> があります。<br><a href="/inu/">犬の持病と、おうちの記録へ</a>'))]
        qas = [("%sの平熱は何度ですか？" % an, "Merck Veterinary Manualは、おしりで測った体温の範囲を%sとしています。資料によって少し幅があります。その子のふだんの体温を、元気なときに測って知っておくと役立ちます。" % rng),
               ("人用の体温計で測れますか？", "衛生のため、人とは分けてペット用にしてください。Animal Medical Centerは、人の子ども用の耳体温計は使わないよう書いています。"),
               ("耳を触ると熱いです。熱がありますか？", "触った感じだけでは分かりません。体温計で測るか、元気・食欲・呼吸の様子とあわせて獣医さんに相談してください。"),
               ("熱があるとき、体を冷やしたほうがいいですか？", "原因によって違います。熱中症のときはすぐ冷やして病院へ、とされていますが、Merck Veterinary Manualは、病気による発熱のときに水で冷やすのは体の調節に逆らう、としています。自己判断せず、病院に電話で聞いてください。"),
               ("毎日測ったほうがいいですか？", "測る頻度は、かかりつけの獣医さんと決めてください。嫌がる子に毎日測るのは負担になります。")]
        record_page(path, "%sの体温｜平熱は何度？おうちでの測り方と記録表" % an,
                    "%sの体温の範囲（直腸で%s）と、おうちでの測り方を大学などの資料からまとめました。耳やわきで測るときの注意、発熱と熱中症の目安、印刷できる体温の記録表つき。" % (an, rng),
                    "%sの体温" % an, "平熱の範囲・測り方・記録表", [(an, "/%s/" % a), ("体温の測り方", path)], "brand",
                    top, "体温の記録表（印刷用）", "体温の記録表を印刷する（A4・20回分）", sheet, bottom, qas,
                    [SRC_MERCK_TEMP, SRC_UCD_VITALS] + ([SRC_CORNELL_HEAT] if a == "inu" else []) + [merck_fever, SRC_MERCK_FEVER_PRO, SRC_PENN_FIRSTAID] + ([SRC_WSU_CAT] if a == "neko" else []) + [SRC_AMC_TEMP, SRC_ENV_HEAT],
                    "このページは、資料にある範囲と測り方の紹介です。体温の数字から病気かどうかの判断はしません。様子がおかしいときは、かかりつけの獣医さんにご相談ください。")


def build_oshikko():
    no_judge = ("回数が多いか少ないかを、判定してくれますか？", "いいえ。このページは資料の紹介と記録の道具です。記録を見せて、かかりつけの獣医さんに確認してください。")
    disc = "このページは、資料にある目安の紹介と、記録のための表です。回数や量から病気かどうかの判断はしません。出ない・いきむ・血が混じるときは、すぐ動物病院に連絡してください。"
    # 猫
    path = "/neko/oshikko/"
    top = [
        '<p class="intro">猫のおしっこの回数について、資料にある目安と、おうちでの数え方をまとめました。下に、1か月分の<b>トイレの記録表</b>があります。腎臓病や糖尿病の経過を見るときにも使えます。</p>',
        '<h2 class="h2s first">すぐ病院へ連絡するとき</h2>',
        karte([("何度もトイレに行くのに、出ない・少ししか出ない", "尿道が詰まっているおそれがあります。Cornell大学は、尿道の詰まりを本当の緊急事態としています。"),
               ("いきむ・鳴く・おしっこに血が混じる・陰部をしきりになめる", "Merck Veterinary Manualは、こうした様子があればすぐ獣医師に連絡するよう書いています。"),
               ("とくにオスの猫", "オスは尿道が細く長いため詰まりやすく、治療しないと2〜3日で命に関わるとされています（International Cat Care、Merck Veterinary Manual）。")]),
        sec("猫のおしっこは1日何回？"),
        '<p class="intro">全米猫獣医師協会（AAFP）の指針は、<b>平均的な猫のおしっこは1日2回（±2回）、うんちは1日1回</b>としています。</p>',
        table(["項目", "資料にある目安"],
              [("おしっこの回数", "1日2回（±2回）<br><small>AAFP</small>"), ("うんちの回数", "1日1回<br><small>AAFP</small>"),
               ("1日の尿の量", "体重1kgあたり10〜20mL<br><small>Merck Veterinary Manual</small>"), ("多尿とされる量", "体重1kgあたり50mLを超える<br><small>Today's Veterinary Practice</small>")], " stg"),
        '<p class="aside">回数の数字だけで、病気かどうかは分かりません。大事なのは<b>その子のふだんと比べて増えた・減った</b>です。ふだんの回数を知るために、まず1〜2週間つけてみてください。</p>',
        sec("回数や量が増える病気"),
        '<p class="intro">Cornell大学は、腎臓の病気・甲状腺の病気・糖尿病では、水をたくさん飲み、おしっこの回数が増えることが多いと説明しています。慢性腎臓病では、おしっこの量が増え、それを補うように水を飲む量も増えます。</p>',
        sec("おうちでの数え方"),
        karte([("固まる砂なら、固まりの数と大きさ", "掃除のときに、おしっこの固まりの数を数えます。いつもより大きい・小さい・数が多いと感じたら、記録表に書きます。"),
               ("掃除は毎日、同じ時間に", "Cornell大学は、固まる砂なら固まりとうんちを毎日取りのぞくよう書いています。AAFPは1日1〜2回としています。時間をそろえると、1日分として数えやすくなります。"),
               ("システムトイレなら、シートの広がりと色", "回数は数えにくいので、シートを替えるときの広がり方や色を見ます。"),
               ("多頭飼いのとき", "どの子のおしっこか分かりにくくなります。トイレの数は「頭数＋1」が目安とされています（AAFP、Cornell大学）。")]),
    ]
    sheet = month_sheet([], ["おしっこの回数<br><small>固まりの数</small>", "大きさ<br><small>大・中・小</small>", "うんち<br><small>回数</small>", "水・ごはん", "気づいたこと"],
                        "掃除のときに数えて書きます。色・血・におい・トイレ以外でした・いきんでいた、などは「気づいたこと」に。")
    bottom = [sec("スマートフォンで残すなら"),
              appcard('おしっこ・うんち・体重・ごはん・皮下点滴をワンタップで記録して、先生に見せるPDFにまとめるなら、<a href="/nyanjin/">にゃん腎ノート</a>（猫の腎臓病の記録アプリ）があります。糖尿病の子には <a href="/nyanto/">にゃん糖ノート</a>。'
                      '<br><a href="/neko/insuiryo/">猫の飲水量の測り方と計算</a>　<a href="/neko/jinzo/">猫の腎臓病（慢性腎臓病）のまとめへ</a>')]
    qas = [("猫のおしっこが1日1回です。少ないですか？", "AAFPの指針では、平均は1日2回で、前後2回の幅があるとされています。急に減った、出にくそうにしている場合は、すぐ病院に連絡してください。ふだんの回数と比べてどうかを、獣医さんに伝えてください。"),
           ("1日に5回以上トイレに行きます。", "回数が増えた理由は、量が増えた場合と、少しずつ何度も出している場合で違います。固まりの大きさも一緒に記録して、獣医さんに見せてください。いきんでいる・出ていないときは、すぐ連絡を。"),
           ("何時間おしっこが出なかったら病院ですか？", "時間の長さより、様子が大事です。トイレに行くのに出ない、いきむ、鳴くときは、時間を待たずにすぐ連絡してください。尿道の詰まりは緊急とされています。"),
           ("おしっこは、どうやって病院に持っていきますか？", "Cornell大学は、吸収しない専用のビーズを入れたトイレから採る方法を挙げています。採り方と容器は、病院に聞いてください。"),
           no_judge]
    record_page(path, "猫のおしっこの回数｜1日何回？トイレ回数の目安と記録表",
                "猫のおしっこは1日何回？全米猫獣医師協会（AAFP）の指針にある目安（1日2回±2回）と、尿の量の目安、すぐ病院へ連絡するサイン、固まりの数での数え方をまとめました。印刷できる1か月分のトイレの記録表つき。",
                "猫のおしっこの回数", "1日何回？ 目安と、トイレの記録表", [("猫", "/neko/"), ("おしっこの回数", path)], "jinzo",
                top, "トイレの記録表（印刷用）", "トイレの記録表を印刷する（A4・1か月分）", sheet, bottom, qas,
                [SRC_AAFP_BEHAV, SRC_MERCK_URINE, SRC_TVP_PUPD, SRC_CORNELL_FLUTD, SRC_CORNELL_SOIL, SRC_ICC_BLOCK, SRC_MERCK_UE_CAT, SRC_CORNELL_CKD2], disc)

    # 犬
    path = "/inu/oshikko/"
    top = [
        '<p class="intro">犬のおしっこの回数について、資料にある目安と、おうちでの記録のしかたをまとめました。下に、1か月分の<b>おしっこの記録表</b>があります。</p>',
        '<h2 class="h2s first">すぐ病院へ連絡するとき</h2>',
        karte([("いきむのに出ない・ぽたぽたとしか出ない", "Merck Veterinary Manualは、おしっこがまったく出ない様子の犬は、すぐに救急の治療が必要としています。"),
               ("鳴く・血が混じる・勢いが弱い", "尿道が詰まっているときに見られるとされています（Merck Veterinary Manual）。")]),
        sec("犬のおしっこは1日何回？"),
        '<p class="intro">「成犬は1日◯回」と回数を示した大学や学会の資料は、見つけられませんでした。資料にあるのは、<b>外へ出る間隔</b>と<b>1日の尿の量</b>の目安です。</p>',
        table(["項目", "資料にある目安"],
              [("成犬の間隔", "できれば約4時間ごとに、外へ出る機会を<br><small>Ohio州立大学</small>"), ("子犬の間隔", "月齢×1時間（前後1時間）がおおよその目安<br><small>Ohio州立大学</small>"),
               ("1日の尿の量", "体重1kgあたり20〜100mL<br><small>Merck Veterinary Manual</small>"), ("多尿とされる量", "体重1kgあたり50mLを超える<br><small>Today's Veterinary Practice</small>")], " stg"),
        '<p class="aside">尿の量は、資料によって幅があります。大事なのは<b>その子のふだんと比べて増えた・減った</b>です。まず1〜2週間つけて、ふだんの回数を知っておきます。</p>',
        sec("回数や量が増える病気"),
        '<p class="intro">Cornell大学は、水を飲む量とおしっこが増える原因として、尿路感染・糖尿病・腎臓病・副腎の病気・子宮蓄膿症・肝臓の病気を挙げ、気づいたら受診するようすすめています。<b>診てもらうまで、水は制限しない</b>よう書かれています。</p>',
        karte([("少しずつ何度もする", "Cornell大学は、尿路感染のサインとして、いきむ・少量を何度もする・家の中での失敗・血が混じる、を挙げています。"),
               ("1回の量が多く、回数も多い", "水を飲む量も増えていないか、あわせて見ます。")]),
        sec("おうちでの記録のしかた"),
        karte([("回数は、正の字で", "散歩のときと、家のトイレシートの両方を数えます。"),
               ("量は「多い・ふつう・少ない」で", "シートなら広がり方、外なら出ている時間の長さが手がかりになります。"),
               ("色と、いつもと違う様子", "濃い・薄い・赤っぽい、いきんでいた、夜中に起きてした、失敗した、など。"),
               ("飲んだ水の量も一緒に", "おしっこが増えたと感じたら、水の量も測っておくと診察で役立ちます。")]),
    ]
    sheet = month_sheet([], ["おしっこの回数", "量<br><small>多・ふつう・少</small>", "うんち<br><small>回数</small>", "水・ごはん", "気づいたこと"],
                        "回数は正の字で。色・血・いきんでいた・夜中にした・失敗した、などは「気づいたこと」に。")
    bottom = [sec("あわせて使える道具"),
              cards([("犬の飲水量の測り方と計算", "/inu/insuiryo/", "1日に飲んだ水を測って、体重1kgあたりの量を出します", None),
                     ("犬の腎臓病と、おうちの記録", "/inu/jinzo/", "皮下点滴・ごはん・体重・検査の数値", None),
                     ("犬の糖尿病と、おうちの記録", "/inu/tonyo/", "インスリン・血糖値・食べた量・体重", None)])]
    qas = [("成犬のおしっこは、1日何回がふつうですか？", "回数を示した大学や学会の資料は見つけられませんでした。Ohio州立大学は、成犬には約4時間ごとに外へ出る機会を、としています。その子のふだんの回数を記録して、そこからの変化を見てください。"),
           ("どのくらい我慢できますか？", "Ohio州立大学は、成犬は8時間以上我慢できると考えてよい、としたうえで、できれば約4時間ごとに機会をつくるようすすめています。病気によっては、もっと頻繁に必要になります。"),
           ("おしっこが増えたので、水を減らしてもいいですか？", "減らさないでください。Cornell大学は、診てもらうまでは、その水が必要だと考えるよう書いています。"),
           no_judge]
    record_page(path, "犬のおしっこの回数｜1日何回？間隔と量の目安、記録表",
                "犬のおしっこは1日何回？大学の資料にある外へ出る間隔の目安（成犬は約4時間ごと）と1日の尿の量、回数が増える病気、すぐ病院へ連絡するサインをまとめました。印刷できる1か月分のおしっこの記録表つき。",
                "犬のおしっこの回数", "間隔と量の目安と、おしっこの記録表", [("犬", "/inu/"), ("おしっこの回数", path)], "brand",
                top, "おしっこの記録表（印刷用）", "おしっこの記録表を印刷する（A4・1か月分）", sheet, bottom, qas,
                [SRC_OSU_DOG, SRC_MERCK_URINE, SRC_TVP_PUPD, SRC_CORNELL_PUPD, SRC_CORNELL_UTI, SRC_MERCK_UE_DOG], disc)


def build_shinpaku():
    for a in ("neko", "inu"):
        an = ANIMAL[a]
        path = "/%s/shinpakusu/" % a
        if a == "inu":
            rows = [("安静時<br><small>Merck Veterinary Manual</small>", "70〜120回"), ("飼い主向けの解説<br><small>Merck Veterinary Manual</small>", "60〜120回"),
                    ("小型犬（約14kg以下）<br><small>American Red Cross</small>", "100〜140回"), ("中型・大型犬<br><small>American Red Cross</small>", "60〜100回"), ("1歳未満の子犬<br><small>American Red Cross</small>", "120〜160回")]
            where = [("左の胸", "左の前足のひじが胸に当たるあたり（5番目の肋骨のあたり）で、心臓の拍動を感じられます。体の右側を下にして寝かせ、その場所に手を当てます（American Red Cross）。"),
                     ("後ろ足の内もも", "犬の脈は、ふつう太ももの動脈で触れます（Merck Veterinary Manual）。足の付け根の内側に、指をそっと当てます。")]
            kuse = ("速くなったり遅くなったりする", "静かにしている健康な犬では、息を吸うと速く、吐くと遅くなり、リズムが不規則なのがふつうです（Merck Veterinary Manual）。")
            wide = "体が大きい動物ほど、心拍はゆっくりになります（Merck Veterinary Manual）。"
            srcs = [SRC_MERCK_HR, SRC_MERCK_HEART_DOG, SRC_REDCROSS_DOG, SRC_ACVIM_MMVD]
            app = '心臓病のわんちゃんの毎日の記録には、<a href="/wanshin/">わん心ノート</a>（寝ているときの呼吸数・お薬・咳・体重）があります。<br><a href="/inu/kokyusu/">犬の呼吸数カウンター</a>　<a href="/inu/shinzo/">犬の心臓病（僧帽弁閉鎖不全症）のまとめへ</a>'
            desc = "犬の心拍数を、15秒タップして数えるカウンター（無料・登録なし）。資料にある目安（安静時70〜120回、小型犬は100〜140回）、胸と内ももでの触り方、呼吸に合わせて速さが変わる理由をまとめました。"
            ans = "Merck Veterinary Manualの表では、安静時は70〜120回です。American Red Crossは、小型犬100〜140回、中型・大型犬60〜100回、子犬120〜160回としています。"
            also = '<p class="aside">心臓病の犬について、ACVIM（米国獣医内科学会）の指針は、おうちで呼吸数と心拍数を見ることをすすめたうえで、悪化を早く知る手がかりとして<b>寝ているときの呼吸数</b>がふだんより増えることを挙げています。毎日ひとつ数えるなら、<a href="/inu/kokyusu/">呼吸数</a>から始めるのがおすすめです。</p>'
        else:
            rows = [("安静時<br><small>Merck Veterinary Manual</small>", "120〜140回"), ("診察のとき<br><small>Merck Veterinary Manual</small>", "150〜220回"), ("応急手当の資料<br><small>American Red Cross</small>", "160〜220回")]
            where = [("左の胸", "左の前足のひじが胸に当たるあたり（5番目の肋骨のあたり）で、心臓の拍動を感じられます（American Red Cross）。"),
                     ("後ろ足の内もも", "足が体につながる付け根の内側に、人さし指と中指を軽く当てます（American Red Cross）。")]
            kuse = ("病院では速くなる", "Merck Veterinary Manualは、診察室の猫では160〜180回を超えることが多いとしています。おうちで落ち着いているときの回数とは、分けて考えます。")
            wide = ""
            srcs = [SRC_MERCK_HR, SRC_MERCK_TRIAGE, SRC_MERCK_HEART_DX, SRC_REDCROSS_CAT]
            app = '猫の心拍数を毎日記録できる専用アプリは、いまありません。日付と一緒にメモしておくと、診察で見せられます。<br><a href="/neko/kokyusu/">猫の呼吸数カウンター</a>　<a href="/neko/">猫の持病と、おうちの記録へ</a>'
            desc = "猫の心拍数を、15秒タップして数えるカウンター（無料・登録なし）。資料にある目安（安静時120〜140回、診察のときは150〜220回）と、胸と内ももでの触り方をまとめました。"
            ans = "Merck Veterinary Manualの表では、安静時は120〜140回、診察のときの目安は150〜220回です。American Red Crossは160〜220回としています。"
            also = '<p class="aside">心臓の病気の経過を見るときは、<a href="/neko/kokyusu/">寝ているときの呼吸数</a>もあわせて数えておくと、診察で役立ちます。</p>'
        guide = [
            ("資料にある、%sの心拍数の目安" % an,
             table(["資料", "1分あたり"], rows, " stg") +
             '<p class="aside">資料によって数字に幅があります。%s<b>その子が落ち着いているときの回数</b>を何回か数えて、ふだんの値を知っておくのがいちばんの手がかりです。</p>' % wide),
            ("どこで触るか", where),
            ("数えるときのコツ", [
                ("落ち着いているときに", "寝ているとき、静かに休んでいるときに数えます。遊んだあとや来客のあとは避けます。"),
                kuse,
                ("嫌がったらやめる", "押さえつけて数えると、それだけで速くなります。なでながら、そっと手を当てます。"),
                ("うまく触れないとき", "分かりにくい子もいます。触る場所は、診察のときに獣医さんに教わると確かです。")]),
            ("何回なら連絡するか",
             '<p class="intro">心拍数が何回を超えたら連絡、という数字を示した飼い主向けの資料は、見つけられませんでした。<b>連絡の目安は、かかりつけの獣医さんに確認してください。</b></p>' + also +
             '<p class="aside">ぐったりしている、失神した、呼吸が苦しそうなときは、数えるより先に、すぐ病院へ連絡してください。</p>'),
        ]
        qas = [("%sの心拍数は、1分間に何回がふつうですか？" % an, ans + "資料で幅があるので、その子のふだんの回数を知っておくことが大切です。"),
               ("なぜ15秒なのですか？", "%sの心拍は速いので、長く数えると数えまちがいが増えます。このカウンターは15秒数えて4倍し、1分あたりの回数を出します。" % an),
               ("数えた回数は保存されますか？", "このページには保存されません。日付と一緒にメモしておいてください。"),
               ("回数が多いか少ないかを、判定してくれますか？", "いいえ。このページは数えるための道具と、資料の紹介です。回数の良し悪しは判断しません。記録を見せて、かかりつけの獣医さんに確認してください。")]
        text = dict(tap="心臓の拍動1回ごとにタップ", start="はじめる（15秒）",
                    how=["落ち着いているとき（寝ているとき・静かに休んでいるとき）に数えます。", "左の胸か、後ろ足の内ももに手を当てて、<strong>トクン</strong>という拍動を探します。",
                         "「はじめる」を押して、拍動1回ごとに大きなボタンをタップします。15秒で止まり、4倍して1分あたりの回数を出します。"],
                    done="15秒で <strong>{n}回</strong>。1分あたり <strong>{m}回</strong> です。")
        counter_page(path, "%sの心拍数カウンター｜15秒タップで数える・1分あたりの目安" % an, desc,
                     "%sの心拍数カウンター" % an, "15秒タップして、1分あたりの回数を出します", [(an, "/%s/" % a), ("心拍数カウンター", path)],
                     "数え方", app, qas, guide=guide, sources=srcs, text=text, dur=15, mul=4)


def build_seki():
    path = "/inu/shinzo/seki-kirokuhyo/"
    top = [
        '<p class="intro">心臓病のわんちゃんの<b>咳</b>を、診察で伝えやすい形で残すための記録表です。咳の原因と、残しておくとよいことを、大学や学会の資料からまとめました。</p>',
        '<h2 class="h2s first">すぐ病院へ連絡するとき</h2>',
        karte([("ひどい咳に、呼吸の苦しさが重なっている", "Tufts大学は、これを緊急とし、すぐに獣医師の診察を受けるよう書いています。"),
               ("失神した", "ひどい咳・呼吸が苦しい・失神は、急いで受診が必要な場合があるとされています（Tufts大学）。"),
               ("歯ぐきや舌が青っぽい", "Cornell大学は、呼吸が苦しい・歯ぐきや舌が青くなる・失神するときは、すぐ受診するよう書いています（気管虚脱の資料）。")]),
        sec("咳は、心臓のせいとは限りません"),
        karte([("心不全で、肺に水がたまる", "Tufts大学は、心臓病の咳は、肺やそのまわりに水がたまって起こることが多いとしています。利尿薬を使っている子の咳がひどくなるのは、心不全が悪くなっているサインのことがあります。"),
               ("大きくなった心臓が、気管支を押す", "ACVIMの指針は、肺に水がなくても、大きくなった心臓がそばの気管支を押して咳が出ることがある、としています。"),
               ("気管や気管支の病気", "僧帽弁の病気になりやすい犬は、気管や気管支の病気も一緒に持っていることが多く、咳があるからといって心不全とは限りません（ACVIM）。Merck Veterinary Manualは、咳と心雑音のある犬の多くは心不全ではなく、慢性気管支炎によることが多いとしています。"),
               ("気管虚脱", "小型犬に多く、ガーガーという乾いた咳が特徴です。興奮・運動・暑さと湿気・首への圧迫で悪くなります（Cornell大学）。くわしくは<a href=\"/inu/kikankyodatsu/\">犬の気管虚脱</a>へ。")]),
        '<p class="aside">どれが原因かは、X線などの検査で獣医さんが見分けます。<b>おうちでできるのは、咳の様子をそのまま残すこと</b>です。</p>',
        sec("残しておくとよいこと", "Tufts大学が、獣医師に伝える材料として挙げているものです。"),
        karte([("動画", "咳をしているところを撮っておきます。音と姿勢が、そのまま伝わります。"),
               ("時間帯", "決まった時間に出るかどうか。朝・昼・夜・寝ているとき。"),
               ("きっかけ", "興奮したとき、食べたあと、水を飲んだあと、夜。"),
               ("回数", "1日にどのくらいか。正の字や「多い・少ない」で十分です。")]),
        sec("咳と一緒に、寝ているときの呼吸数を"),
        '<p class="intro">Merck Veterinary Manualは、肺に水がたまっていないかを知る手がかりとして、飼い主が寝ているときの呼吸数を数えること（ぐっすり寝ているとき・涼しい場所で）を挙げています。ACVIMの指針も、ふだんより呼吸数が増えることを、悪化を早く知る手がかりとしています。咳だけでは分からないことが、呼吸数と並べると見えてきます。</p>',
        cards([("犬の呼吸数カウンター", "/inu/kokyusu/", "寝ているときの呼吸を30秒タップして数えます", None)]),
    ]
    sheet = month_sheet([("咳が出た時間帯", 4), ("きっかけ", 3), ("そのほか", 2)],
                        ["朝", "昼", "夜", "寝て<br>いるとき", "興奮", "食後・<br>水のあと", "散歩・<br>運動", "寝ているとき<br>の呼吸数", "動画・気づいたこと"],
                        "時間帯ときっかけは、出たら○か正の字。動画を撮った日は「動」。吐き出した・苦しそうだった、などは右の欄に。")
    bottom = [sec("スマートフォンで残すなら"),
              appcard('咳・寝ているときの呼吸数・お薬・体重をまとめて記録し、先生に見せるPDFにするなら、<a href="/wanshin/">わん心ノート</a>（犬の心臓病の記録アプリ）があります。<br><a href="/inu/shinzo/">犬の心臓病（僧帽弁閉鎖不全症）のまとめへ</a>')]
    qas = [("咳が出たら、心臓病が悪くなったということですか？", "そうとは限りません。ACVIMの指針は、咳があるからといって心不全の症状とは限らないとしています。気管や気管支の病気でも咳は出ます。記録と動画を持って、獣医さんに相談してください。"),
           ("咳止めを飲ませてもいいですか？", "自己判断では飲ませないでください。Merck Veterinary Manualは、うっ血性心不全の治療では、咳止めは一般にはすすめられないとしています。使うかどうかは獣医さんが決めます。"),
           ("夜や明け方に咳が出ます。", "時間帯は、獣医さんが原因を考える材料になります。この表の「夜」「寝ているとき」に印をつけ、できれば動画も撮ってください。"),
           ("どのくらい咳が出たら受診ですか？", "回数の目安を示した資料は見つけられませんでした。増えてきた、呼吸数も増えている、元気や食欲が落ちたときは、早めに連絡してください。呼吸が苦しそうなとき・失神したときは、すぐに。"),
           ("猫でも使えますか？", "Tufts大学とCornell大学は、猫は心臓病で咳をすることが少ないとしています。猫の咳は、ほかの原因を調べるために受診してください。")]
    record_page(path, "犬の心臓病 咳の記録表（印刷用）｜咳の原因と、残しておくこと",
                "心臓病の犬の咳の記録表（A4・1か月分・無料）。咳が出た時間帯・きっかけ・寝ているときの呼吸数を書けます。咳の原因（肺の水・心臓の拡大・気管や気管支の病気）と、すぐ受診するサインを大学と学会の資料から。",
                "犬の心臓病 咳の記録表", "咳の原因と、残しておくこと", [("犬", "/inu/"), ("心臓病", "/inu/shinzo/"), ("咳の記録表", path)], "shinzo",
                top, "咳の記録表（印刷用）", "咳の記録表を印刷する（A4・1か月分）", sheet, bottom, qas,
                [SRC_TUFTS_COUGH, SRC_TUFTS_DOG, SRC_ACVIM_MMVD, SRC_MERCK_HF, SRC_MERCK_HF_DOG, SRC_CORNELL_TRACHEA,
                 ("Cornell University College of Veterinary Medicine「Pets Get Heart Disease Too」", "https://www.vet.cornell.edu/pets-get-heart-disease-too", "猫は心臓病で咳をすることがとても少ない")],
                "このページは、資料の紹介と、記録のための表です。咳の原因の判断や、お薬の判断はしません。咳が続くとき・ひどくなったときは、かかりつけの獣医さんにご相談ください。")


def build_gohan():
    path = "/neko/jinzo/gohan-kirokuhyo/"
    top = [
        '<p class="intro">腎臓病の猫さんの<b>ごはん</b>を、診察で伝えやすい形で残すための記録表です。腎臓用の療法食のことと、切り替えの進め方を、IRIS（国際獣医腎臓病研究グループ）などの資料からまとめました。</p>',
        sec("腎臓用の療法食とは"),
        '<p class="intro">IRISは、腎臓用の療法食を、<b>リンを減らし、質のよいたんぱく質の量を調整し、カロリーを高め</b>、ビタミンB群・オメガ3脂肪酸・抗酸化成分・カリウムを加えた食事と説明しています。</p>',
        karte([("資料にある効果", "IRISは、これまでの研究は、腎臓用の食事のほうが経過がよい（より長く生き、尿毒症の発作が少ない）という結論を強く支えている、としています。"),
               ("いつから", "IRISは、ステージ2で検討し、ステージ3と4では与えることをすすめています。始める時期は、かかりつけの獣医さんと決めます。"),
               ("一般のフードとの違い", "Tufts大学は、お店で買える一般のフードは、腎臓病の子にはリンとたんぱく質が多すぎる、としています。")]),
        sec("切り替えの進め方"),
        '<p class="intro">IRISは、元のごはんに新しいごはんを少しずつ混ぜ、<b>2〜3週間かけて</b>切り替える方法を示し、猫は3週間かけたほうが受け入れやすいとしています。</p>',
        table(["週", "腎臓用", "元のごはん"], [("1週目", "25％", "75％"), ("2週目", "50％", "50％"), ("3週目", "75％", "25％"), ("4週目", "100％", "—")]),
        karte([("混ぜるのを嫌がる子は、並べて出す", "International Cat Careは、7〜14日以上かけて切り替えること、古いごはんと新しいごはんを少しずつ隣に並べて出す方法を挙げています。混ぜると食べなくなる子もいるので、少量で試します。"),
               ("少し温める", "IRISは、缶詰は室温より少し温かくして出すようすすめています。International Cat Careは、30℃前後としています。"),
               ("少しずつ、回数を分けて", "少量を何回かに分けると、食べやすくなります（IRIS）。"),
               ("ごはんに薬を混ぜない", "IRISは、薬をごはんに混ぜると食べる量が減ったり、そのごはんを嫌いになったりするため、すすめていません。"),
               ("具合が悪いときに始めない", "IRISは、入院中には新しい療法食を始めず、落ち着いて家に戻ってから試すよう書いています。")]),
        sec("食べないとき"),
        karte([("何も食べないより、元のごはんを", "International Cat Careは、新しいごはんをまったく食べないときは、元のごはんを出し続けて、動物病院に連絡するよう書いています。"),
               ("食べない時間を長くしない", "Cornell大学は、慢性腎臓病の猫は、比較的短いあいだ食べないだけでも大きな問題が起こりうるとし、切り替え中もかならず食べていることを確かめるよう書いています。"),
               ("全部を切り替えられなくても", "IRISは、100％に切り替えられないときは、療法食を一部だけ混ぜる方法もカロリーを保つ助けになる、としています。International Cat Careは、食欲を助ける薬について獣医さんに相談する方法も挙げています。")]),
        '<p class="aside">何日食べなければ受診、という日数を示した資料は見つけられませんでした。食べる量が減ってきたら、早めに連絡してください。この記録表の「食べた割合」が、そのまま説明の材料になります。</p>',
        sec("おやつ・水"),
        karte([("上にのせるものは少しだけ", "IRISは、療法食への興味を引くために上にのせるものは、1日のカロリーの10％未満としています。"),
               ("避けたいおやつ", "Tufts大学は、肉やチーズなどたんぱく質の多いもの、チーズ・パン・ハムなど塩分の多いものを避けるよう書いています。"),
               ("水をたくさん飲めるように", "Cornell大学とInternational Cat Careは、できればウェットの療法食にすること、きれいな水を家の何か所かに置くこと、流れる水の器を試すことを挙げています。")]),
        sec("記録しておくと、診察で役立つこと"),
        '<p class="intro">IRISは、栄養の確認として、<b>体重・体型・筋肉のつき方・食べているカロリー</b>と、フード・おやつ・サプリメント・薬を飲ませるために使うものまで含めた食事の内容を見るよう書いています。おうちでは、何を・どのくらい食べたかを毎日ひとこと残しておくと、そのまま伝えられます。</p>',
    ]
    sheet = month_sheet([("朝", 2), ("夜", 2), ("そのほか", 4)],
                        ["ごはんの<br>種類", "食べた<br>割合", "ごはんの<br>種類", "食べた<br>割合", "おやつ・<br>その他", "吐いた", "体重", "気づいたこと"],
                        "食べた割合は「10割・5割・2割」のように。種類は 療＝療法食、元＝元のごはん、ウ＝ウェット、ド＝ドライ など、分かる書き方で。体重は量った日だけ。")
    bottom = [sec("あわせて使える道具"),
              cards([("猫のカロリー計算", "/neko/calorie/", "体重から1日に必要なカロリーとフードの量", None),
                     ("猫の体型の早見表（BCS）", "/neko/bcs/", "肋骨・くびれ・お腹の線で、体型を9段階で見ます", None),
                     ("猫の飲水量の測り方と計算", "/neko/insuiryo/", "1日に飲んだ水を測って、体重1kgあたりの量を出します", None),
                     ("猫の腎臓病（慢性腎臓病）", "/neko/jinzo/", "症状・検査・ステージ・治療の流れと、おうちの記録", None)]),
              sec("スマートフォンで残すなら"),
              appcard('ごはん・体重・お薬・皮下点滴をワンタップで記録して、検査の数値と一緒に先生に見せるPDFにまとめるなら、<a href="/nyanjin/">にゃん腎ノート</a>（猫の腎臓病の記録アプリ）があります。')]
    qas = [("療法食を食べてくれません。", "まず、元のごはんを出して食べられるようにし、動物病院に連絡してください（International Cat Care）。切り替えをゆっくりにする、温める、並べて出す、などの方法があります。"),
           ("療法食は、どのメーカーのものがよいですか？", "このページでは扱いません。その子の検査の数値や好みで変わるため、かかりつけの獣医さんと決めてください。"),
           ("療法食と、ふつうのフードを混ぜてもいいですか？", "IRISは、100％に切り替えられないときに、療法食を一部混ぜる方法もカロリーを保つ助けになるとしています。割合は、獣医さんと相談してください。"),
           ("リンの吸着剤を使えば、ふつうのごはんでもいいですか？", "IRISは、たんぱく質の多いごはんにリン吸着剤を足す方法の効果は疑わしい、としています。使うかどうかは獣医さんが決めます。"),
           ("手作りのごはんでもいいですか？", "このページでは扱いません。かならず獣医さんに相談してください。")]
    record_page(path, "猫の腎臓病 ごはんの記録表（印刷用）｜療法食への切り替えと、食べないとき",
                "腎臓病の猫のごはんの記録表（A4・1か月分・無料）。朝夜に食べた種類と割合、おやつ、体重を書けます。腎臓用の療法食の中身、3週間かけた切り替えの進め方、食べないときにすることを、IRISなどの資料から。",
                "猫の腎臓病 ごはんの記録表", "療法食への切り替えと、食べないとき", [("猫", "/neko/"), ("腎臓病", "/neko/jinzo/"), ("ごはんの記録表", path)], "jinzo",
                top, "ごはんの記録表（印刷用）", "ごはんの記録表を印刷する（A4・1か月分）", sheet, bottom, qas,
                [SRC_IRIS_DIET, SRC_ICC_CKD, SRC_CORNELL_CKD2, SRC_TUFTS_KIDNEY],
                "このページは、資料の紹介と、記録のための表です。フードの種類や量の判断はしません。食事の内容は、かかりつけの獣医さんにご相談ください。")


def build_inu_gohan():
    path = "/inu/jinzo/gohan-kirokuhyo/"
    top = [
        '<p class="intro">腎臓病のわんちゃんの<b>食事</b>について、療法食・おやつ・食べてはいけないものを、IRISやTufts大学などの資料からまとめました。下に、1か月分の<b>ごはんの記録表</b>があります。</p>',
        '<h2 class="h2s first">食べたら、すぐ病院へ連絡するもの</h2>',
        '<p class="intro"><b>ぶどう・レーズン</b>は、犬に急な腎不全を起こすことがあります。危ない量は予測できないため、Cornell大学は、少しでも食べたら緊急と考え、症状を待たずに連絡するよう書いています。</p>',
        sec("腎臓用の療法食とは"),
        '<p class="intro"><b>リン・たんぱく質・塩分を減らし</b>、魚油のオメガ3脂肪酸を加えた食事です。いちばん大切なのはリンを減らすこととされています（Tufts大学）。</p>',
        karte([("資料にある効果", "療法食を食べた犬や猫では、尿毒症の発作が起こるまでの期間が長くなったと報告されています（Merck Veterinary Manual）。"),
               ("いつから", "IRISは、ステージ2で検討し、ステージ3と4では与えることをすすめています。食欲が落ちる前のほうが始めやすい、とも書かれています。"),
               ("一般のフードとの違い", "お店で買える一般のフードは、ごく軽い場合を除いて、リンとたんぱく質が多すぎるとされています（Tufts大学）。療法食は、獣医さんを通して選びます。"),
               ("始めるのを避けたいとき", "吐き気があるときや、入院中で緊張しているときに始めると、そのフードを嫌いになることがあります（Today's Veterinary Practice）。")]),
        sec("おやつの選び方"),
        '<p class="intro">Tufts大学は、おやつは<b>1日のカロリーの10％まで</b>としています。薬を包む食べ物や、食卓のおすそ分けも数に入れます。</p>',
        table(["", "Tufts大学の資料にあるもの"],
              [("リンの少ない例", "すいか、さやいんげん、ズッキーニ、りんご、にんじん、ブルーベリー、バナナ、ブロッコリー"),
               ("避けたいもの<br><small>リン・たんぱく質</small>", "多くの肉、ジャーキー、牛皮のガム、豚の耳、角、骨"),
               ("避けたいもの<br><small>塩分</small>", "チーズ、パン、ハムなどの加工肉、多くの市販のおやつ")], " stg"),
        '<p class="aside">その子の数値や、ほかの病気（糖尿病・膵炎など）によって、合うものは変わります。はじめてのものは、<b>あげる前にかかりつけの獣医さんに確認してください。</b>療法食への切り替えが終わるまでは、新しいおやつを増やさないようすすめられています。</p>',
        sec("食べてはいけないもの"),
        karte([("ぶどう・レーズン", "腎臓に急な障害を起こします。タマリンドやクリームタータ（酒石酸の入った製菓材料）も、同じ成分が疑われています（Cornell大学）。"),
               ("玉ねぎ・にんにく・ねぎの仲間", "赤血球がこわれて、貧血を起こすことがあります（ASPCA）。スープや煮汁にも気をつけます。"),
               ("チョコレート・アボカド・キシリトール", "Tufts大学とASPCAが、あげてはいけないものに挙げています。"),
               ("塩分の多い食べ物", "ASPCAが避けるものに挙げています。")]),
        sec("食べないとき"),
        karte([("まず、理由を確かめる", "吐き気や薬の副作用が隠れていることがあります。味の好みと決める前に、獣医さんに相談します（Tufts大学）。"),
               ("別の味や形を試す", "メーカー、味、食感を変える、ウェットにする、水を足す、少し温めるなどの方法があります（Cornell大学）。温かいほうが好きな子も、冷たいほうが好きな子もいます（Tufts大学）。"),
               ("食欲を助ける薬", "食欲を出す薬や、栄養チューブについて相談できます（Tufts大学）。")]),
        '<p class="aside">何日食べなければ受診、という日数を示した資料は見つけられませんでした。食べる量が減ってきたら、早めに連絡してください。</p>',
        sec("手作りのごはん"),
        '<p class="intro">手作りにする場合は、獣医の栄養の専門家に設計してもらうようすすめられています（Today\'s Veterinary Practice）。自己判断で材料を替えたり、サプリメントを省いたりすると、栄養が足りなくなることがあります（Tufts大学）。</p>',
        sec("水分"),
        '<p class="intro">どのステージでも、新鮮な水をいつでも飲めるようにします（IRIS）。ウェットフードにする、水の器を何か所かに置く、ごはんに水を足すのも役立ちます（Merck Veterinary Manual）。</p>',
        sec("記録しておくと、診察で役立つこと"),
        '<p class="intro">Merck Veterinary Manualは、食べている量・体重・体型・筋肉のつき方を定期的に見るようすすめています。朝は食べず夜は食べる、数日で飽きる、といった<b>食べ方のくせ</b>も、フードを選ぶ手がかりになります（Tufts大学）。</p>',
    ]
    sheet = month_sheet([("朝", 2), ("夜", 2), ("そのほか", 4)],
                        ["ごはんの<br>種類", "食べた<br>割合", "ごはんの<br>種類", "食べた<br>割合", "おやつ・薬を<br>包んだもの", "吐いた", "体重", "気づいたこと"],
                        "食べた割合は「10割・5割・2割」のように。種類は 療＝療法食、ウ＝ウェット、ド＝ドライ など、分かる書き方で。体重は量った日だけ。")
    bottom = [sec("あわせて使える道具"),
              cards([("犬の腎臓病（慢性腎臓病）", "/inu/jinzo/", "症状・検査・ステージ・治療の流れと、おうちの記録", None),
                     ("犬のカロリー計算", "/inu/calorie/", "体重から1日に必要なカロリーとフードの量", None),
                     ("犬の飲水量の測り方と計算", "/inu/insuiryo/", "1日に飲んだ水を測って、体重1kgあたりの量を出します", None),
                     ("犬の皮下点滴の記録表", "/inu/jinzo/hika-tenteki-kirokuhyo/", "日付・量・刺した場所を1か月分。印刷できます", None)])]
    qas = [("さつまいもはあげてもいいですか？", "今回調べた資料には、腎臓病の犬とさつまいもについての記載が見つかりませんでした。カリウムなどの数値によって合わないこともあるので、かかりつけの獣医さんに確認してください。"),
           ("ささみや卵はどうですか？", "Tufts大学は、多くの肉をリンとたんぱく質の多いおやつとして、避けるものに挙げています。たんぱく質の量はその子の状態で変わるため、獣医さんと決めてください。"),
           ("療法食に、ふつうのフードを混ぜてもいいですか？", "療法食の効果が弱くなることがあります。療法食だけでは食べないときは、どのくらい混ぜてよいかを獣医さんに相談してください。"),
           ("療法食は、どのメーカーのものがよいですか？", "このページでは扱いません。腎臓用の療法食でも中身は同じではなく、自由に入れ替えられるとは限らない、とされています（Tufts大学）。かかりつけの獣医さんと決めてください。")]
    record_page(path, "犬の腎臓病の食事｜療法食・おやつ・食べてはいけないものと、ごはんの記録表",
                "腎臓病の犬の食事について、療法食の中身といつから始めるか、リンの少ないおやつの例、食べてはいけないもの、食べないときの工夫を、IRIS・Tufts大学・Cornell大学などの資料からまとめました。印刷できる1か月分の記録表つき。",
                "犬の腎臓病の食事と記録表", "療法食・おやつ・食べてはいけないもの", [("犬", "/inu/"), ("腎臓病", "/inu/jinzo/"), ("食事と記録表", path)], "jinzo",
                top, "ごはんの記録表（印刷用）", "ごはんの記録表を印刷する（A4・1か月分）", sheet, bottom, qas,
                [SRC_TUFTS_DOGTREAT, SRC_TUFTS_KIDNEY, SRC_IRIS_DOG_TX, SRC_MERCK_RENAL, SRC_CORNELL_GRAPE, SRC_ASPCA_FOOD, SRC_CORNELL_REFUSE, SRC_TUFTS_PICKY, SRC_TUFTS_HOME, SRC_TVP_CKDDIET],
                "このページは、資料の紹介と、記録のための表です。フードやおやつの種類、量の判断はしません。食事の内容は、かかりつけの獣医さんにご相談ください。")


def build_tenkan():
    path = "/inu/tenkan-kirokuhyo/"
    qas = [("発作が1回だけで、すぐ元気になりました。受診は必要ですか？", "はい。短い発作が1回だけでも、受診して相談するようTexas A&M大学はすすめています。動画と記録を持っていきます。夜間に迷うときは、救急の病院に電話で聞いてください。"),
           ("前兆はありますか？", "落ち着かない、不安そう、甘えてくる、いらいらするなどの変化が、数時間〜数日前から見られる子がいます。ない子も多く、あっても気づけないことがあります。記録に残すと、その子のくせが見えてくることがあります。"),
           ("舌をかまないように、口に何か入れたほうがいいですか？", "入れないでください。強くかまれる危険があります。Cornell大学は、口に近づかないよう説明しています。"),
           ("抱きしめたり、声をかけたりしていいですか？", "発作中は意識がなく、体の動きも自分で止められません。抱きしめず、まわりの物をどけて見守ります。発作のあとも混乱して、いつもと違う行動をすることがあります。"),
           ("ハエを追うような動きや、口をカチカチさせるのも発作ですか？", "部分的な発作で見られることがありますが、ほかの原因のこともあります。見た目では決められないので、動画を撮って獣医師に見せてください。"),
           ("薬を飲ませ忘れました。", "次の回に2回分をあげず、すぐ病院に電話して指示を受けてください。自己判断で薬をやめたり、量を変えたりするのも避けます。")]
    faq_h, faq_ld = faq(qas)
    sheet = blank_sheet(TENKAN_COLS, 0,
                        TENKAN_TOP,
                        "意識・尿便・動画は、あり○ なし×。5分を超える・24時間に2回以上・意識が戻らないうちにまた始まる → すぐ救急の病院へ。", [""] * 20)
    body = "\n".join([
        '<div class="noprint">',
        '<h2 class="h2s first">すぐ救急の病院へ行くとき</h2>',
        karte([("発作が5分を超えて続く", "命に関わります。3分を超えたら病院に電話し、向かう準備を始めます。"), ("24時間のうちに2回以上起きた", "あいだに元気に見えても、すぐに受診します。"),
               ("意識がしっかり戻らないうちに、また始まった", "時間の長さに関係なく、救急です。"), ("毒になるものを食べたかもしれない", "チョコレート、キシリトール、殺鼠剤など。食べたものの袋も持っていきます。")]),
        '<p class="aside">発作止めの薬を処方されている子は、病院の指示どおりに使います。</p>',
        sec("発作が起きたら"),
        steps_html(["<b>時計を見ます。</b>始まった時刻が、いちばん大事な記録です。", "<b>まわりの物をどけます。</b>ソファや階段の近くなら、落ちないようにします。", "<b>口に手を近づけません。</b>何も入れません。体も押さえつけません。",
                    "<b>動画を撮ります。</b>できれば全身と顔が入るように。危ないときは安全が先です。", "終わったら、終わった時刻を残して、静かに見守ります。"]),
        sec("記録しておくこと"),
        karte([("前", "何をしていたか（寝ていた・散歩のあとなど）。落ち着かない、甘えるなどの変化。"), ("最中", "続いた時間、意識、全身か体の一部か、尿や便。"), ("あと", "ふらつく、歩き回る、見えていない様子、よく食べるなど。いつもの様子に戻るまでの時間。"),
               ("薬", "その日に飲ませた時刻。飲ませ忘れや、薬を変えた日も。")]),
        '<p class="intro">発作の回数・長さ・間隔は、薬を始めるか、今の薬でよいかを獣医師が考える材料になります。発作のなかった月も「0回」と書いておくと、変化が分かります。</p>',
        "</div>",
        sec("発作の記録表（印刷用）"), print_btn("発作の記録表を印刷する（A4・20回分）"), sheet,
        '<div class="noprint">',
        '<p class="aside">犬のてんかん専用のアプリはありません。この表を印刷して、動画と一緒にお使いください。原因・検査・治療の流れは<a href="/inu/tenkan/">犬のてんかん</a>のページにまとめています。毎日の薬は<a href="/inu/kusuri/">投薬チェック表</a>に残せます。</p>',
        sec("よくある質問"), faq_h, sources_html([SRC_CORNELL_IE, SRC_CORNELL_SZ, SRC_TAMU_SZ, SRC_IVETF]),
        '<p class="disclaimer">このページは、大学などの資料の紹介と、記録のための表です。てんかんかどうかの診断や、薬の判断はしません。はじめての発作は、かならず動物病院を受診してください。</p>', "</div>"])
    write_page(path, "犬のてんかん 発作の記録表（印刷用）｜発作が起きたらすること・救急の目安",
               "犬のてんかん発作の記録表（A4・20回分・無料）。続いた時間、意識、体の動き、前兆、戻るまでの様子を書けます。発作が起きたらすること、すぐ救急へ行く目安（5分を超える・24時間に2回以上）、動画の撮り方を大学の資料から。",
               "犬のてんかん 発作の記録表", "発作が起きたらすることと、残しておくこと", body,
               crumbs=[("犬", "/inu/"), ("発作の記録表", path)], color="brand", extra_ld=[faq_ld], article=True)


def build_neko_tenkan():
    path = "/neko/tenkan-kirokuhyo/"
    icc = "International Cat Care"
    qas = [("発作が1回だけで、すぐ元気になりました。受診は必要ですか？", "受診して相談してください。猫の発作は、脳の病気や体のほかの病気、毒になるものなど、いろいろな原因で起きると%sは説明しています。原因を調べるのは獣医師です。動画と記録を持っていきます。" % icc),
           ("猫のてんかんは、めずらしいのですか？", "原因の見つからないてんかんは、猫の発作の原因としては多くないとされています（%s）。発作があったからてんかん、とは決められません。診断は動物病院で受けてください。" % icc),
           ("前ぶれはありますか？", "よだれが出る、うなる、うろうろ歩くなどの変化が先に見られる子がいます。何もない子もいます。気づいたことを記録に残すと、その子のくせが見えてくることがあります。"),
           ("よだれや、顔のぴくつきだけのこともありますか？", "体の一部だけの発作では、よだれ、まぶたや顔のぴくつき、鳴く、うなる、かむような口の動き、頭や足の変わった動きが見られることがあります。全身の発作より気づきにくいとされています。見た目では決められないので、動画を撮って獣医師に見せてください。"),
           ("発作のあと、ふらついたり、見えていないようだったりします。", "発作のあとは、ぼんやりする、ふらつく、一時的に目が見えない、ぐったりするなどの様子が見られることがあります。戻るまでの時間は、数秒から数時間と幅があります（%s）。戻るまでの時間と様子を記録して、気になるときは病院に電話してください。" % icc),
           ("薬を飲ませ忘れました。", "どうするかは薬によって違います。自己判断でまとめて飲ませたり、やめたり、量を変えたりせず、かかりつけの獣医師に確認してください。")]
    faq_h, faq_ld = faq(qas)
    sheet = blank_sheet(TENKAN_COLS, 0, TENKAN_TOP,
                        "意識・尿便・動画は、あり○ なし×。5分を超えて続く・短いあいだに何度も続く → すぐ動物病院に連絡。", [""] * 20)
    body = "\n".join([
        '<div class="noprint">',
        '<h2 class="h2s first">すぐ動物病院に連絡するとき</h2>',
        karte([("発作が5分を超えて続く", "救急です。すぐに動物病院へ連絡します。多くの発作は1〜3分でおさまるとされています。"),
               ("短いあいだに、発作が何度も続く", "あいだに少し落ち着いたように見えても、すぐに連絡します。"),
               ("毒になるものに心当たりがある", "殺虫成分のペルメトリンなど、口に入ったり体についたりしたものが発作の原因になることがあります。すぐ病院に電話して、何が・いつかを伝えます。")]),
        '<p class="aside">夜間や休日に連絡できる病院を先に調べて、下の表に書いておくと安心です。発作止めの薬を処方されている子は、病院の指示どおりに使います。</p>',
        sec("発作が起きたら"),
        steps_html(["<b>時計を見ます。</b>始まった時刻が、いちばん大事な記録です。", "<b>落ち着いて、そっと見守ります。</b>体にさわったり、抱き上げたりしません。",
                    "<b>けがをしない場所か、確かめます。</b>棚の上や階段の近くなら、落ちないようにします。動かすときは、爪や歯に気をつけます。",
                    "<b>動画を撮ります。</b>できれば全身と顔が入るように。安全が先です。", "終わったら、終わった時刻を残して、静かに見守ります。"]),
        sec("記録しておくこと"),
        karte([("前", "何をしていたか（寝ていた・食事のあとなど）。よだれ、うなる、うろうろ歩くなどの変化。"), ("最中", "続いた時間、意識、全身か顔や体の一部か、よだれ、尿や便。"),
               ("あと", "ふらつく、見えていない様子、ぼんやりする、ぐったりするなど。いつもの様子に戻るまでの時間。"), ("薬", "その日に飲ませた時刻。飲ませ忘れや、薬を変えた日も。")]),
        '<p class="intro">発作の回数、続いた時間、強さ、様子の記録と動画は、獣医師が治療を考える助けになります。発作のなかった月も「0回」と書いておくと、変化が分かります。</p>',
        "</div>",
        sec("発作の記録表（印刷用）"), print_btn("発作の記録表を印刷する（A4・20回分）"), sheet,
        '<div class="noprint">',
        '<p class="aside">猫のてんかん専用のアプリはありません。この表を印刷して、動画と一緒にお使いください。毎日の薬は<a href="/neko/kusuri/">投薬チェック表</a>に残せます。</p>',
        sec("よくある質問"), faq_h, sources_html([SRC_ICC_SZ, SRC_TAMU_SZ_CAT]),
        '<p class="disclaimer">このページは、専門団体や大学の資料の紹介と、記録のための表です。てんかんかどうかの診断や、薬の判断はしません。はじめての発作は、かならず動物病院を受診してください。</p>', "</div>"])
    write_page(path, "猫のてんかん 発作の記録表（印刷用）｜発作が起きたらすること・連絡の目安",
               "猫のてんかん・発作の記録表（A4・20回分・無料）。続いた時間、意識、体の動き、前後の様子、薬の時刻を書けます。発作が起きたらすること、すぐ動物病院に連絡する目安（5分を超える・何度も続く）、動画を撮ることを専門団体の資料から。",
               "猫のてんかん 発作の記録表", "発作が起きたらすることと、残しておくこと", body,
               crumbs=[("猫", "/neko/"), ("発作の記録表", path)], color="brand", extra_ld=[faq_ld], article=True)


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
        lines.append("  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>" % (BASE, p, NEW_LASTMOD[p]["date"]))
    for p in keep:
        lines.append("  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>" % (BASE, p, EN_LASTMOD))
    lines.append("</urlset>")
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    lp = os.path.join(ROOT, "llms.txt")
    t = open(lp, encoding="utf-8").read()
    t = re.sub(r"最終更新 \d{4}-\d{2}-\d{2}", "最終更新 " + TODAY, t)
    open(lp, "w", encoding="utf-8", newline="\n").write(t)
    json.dump(NEW_LASTMOD, open(LASTMOD_FILE, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=0, sort_keys=True)


EN_LASTMOD = "2026-11-18"

if __name__ == "__main__":
    write_assets()
    build_top()
    build_animal_hubs()
    build_disease_hubs()
    build_sheets()
    build_counters()
    build_kusuri()
    build_bcs()
    build_insuiryo()
    build_nenrei()
    build_calorie()
    build_rinyushoku()
    build_foods()
    build_taiju()
    build_kensachi()
    build_tenteki_qa()
    build_hinmoku()
    build_calendar()
    build_hannou()
    build_inu_kusuri()
    build_tenkan()
    build_taion()
    build_oshikko()
    build_shinpaku()
    build_seki()
    build_gohan()
    build_inu_gohan()
    build_neko_tenkan()
    build_apps()
    build_library()
    build_en()
    write_sitemap_and_llms()
    print("作ったページ: %d（CSS %s）" % (len(PAGES), CSS_VER))
    for p in PAGES:
        print(" ", p)
