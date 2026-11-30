# -*- coding: utf-8 -*-
"""おまもりカルテ: 猫・犬・子どもの入口ページ、記録表、呼吸数カウンターを作る。

使い方: python -X utf8 _build/build.py   （リポジトリの直下で実行）
- このフォルダ（_build）は先頭が「_」なので GitHub Pages では公開されない。
- 製品ページ（/nyanjin/ など）と英語ページは作らない。名前の書き換えは rename_brand() だけ。
- ドメインを付け替えるときは BASE を変えて実行し直し、既存ページは set_domain() で置き換える。
"""
import json, os, re, sys

BASE = "https://omamorikarte.com"
OLD_BASE = "https://pocket-tools-jp.github.io"
SITE = "おまもりカルテ"
OPERATOR = "おまもりカルテ（Steelstyle株式会社）"
TODAY = "2026-11-30"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CSS = """
  *{margin:0;padding:0;box-sizing:border-box;-webkit-font-smoothing:antialiased}
  :root{--text:#4B4639;--muted:#8f857a;--line:#EDE7DA;--soft:#FAF7F0;--accent:%(accent)s;--accent-dark:%(dark)s}
  body{font-family:-apple-system,"Hiragino Sans","Hiragino Kaku Gothic ProN","Segoe UI",Roboto,"Noto Sans JP",sans-serif;color:var(--text);background:#fff;line-height:1.8}
  .wrap{max-width:680px;margin:0 auto;padding:0 20px}
  .crumb{font-size:12.5px;color:var(--muted);padding-top:18px}
  .crumb a{color:var(--muted)}
  header{padding:30px 0 8px;text-align:center}
  h1{font-size:26px;font-weight:800;color:var(--accent-dark);line-height:1.4}
  .tag{color:var(--muted);font-size:15px;margin-top:8px}
  h2.sec{font-size:13px;color:var(--muted);font-weight:700;letter-spacing:.06em;margin:40px 0 14px;text-align:center}
  .who{background:var(--soft);border:1px solid var(--line);border-radius:12px;padding:16px 20px;font-size:14.5px}
  .feat{border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin-bottom:12px}
  .feat h3{font-size:16px;font-weight:800;color:var(--accent-dark)}
  .feat p{font-size:14px;color:#6b6355;margin-top:4px}
  ul.cards{list-style:none}
  ul.cards li{border:1px solid var(--line);border-radius:12px;padding:14px 18px;margin-bottom:10px;font-size:14px;color:#6b6355}
  ul.cards a{font-size:16px;font-weight:800;color:var(--accent-dark);text-decoration:none}
  ul.cards .soon{font-size:12px;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:1px 9px;margin-left:6px;white-space:nowrap}
  .app{margin:26px 0;border:2px solid var(--accent);border-radius:14px;padding:16px 18px;font-size:14.5px}
  .app a{font-weight:800;color:var(--accent-dark)}
  ol.steps,ul.plain{margin:0 0 0 1.3em;font-size:14.5px;color:#6b6355}
  details{border-bottom:1px solid var(--line);padding:12px 2px}
  summary{font-weight:700;cursor:pointer;font-size:15px}
  details p{font-size:14px;color:#6b6355;margin-top:6px}
  .disclaimer{font-size:12.5px;color:var(--muted);margin-top:28px}
  footer{margin:40px 0 56px;padding-top:18px;border-top:1px solid var(--line);text-align:center;font-size:13px;color:var(--muted)}
  footer a{color:#2383e2;text-decoration:none;margin:0 8px}
"""

SHEET_CSS = """
  .wrap{max-width:820px}
  .printbar{text-align:center;margin:18px 0}
  .printbar button{border:none;background:var(--accent);color:var(--accent-dark);font-weight:800;border-radius:999px;padding:12px 26px;font-size:15px}
  .sheet{border:1px solid var(--line);border-radius:12px;padding:16px;overflow-x:auto}
  .sheet .top{display:flex;gap:18px;flex-wrap:wrap;font-size:13.5px;margin-bottom:10px}
  .sheet .top span{border-bottom:1px solid #999;min-width:150px;display:inline-block}
  table{border-collapse:collapse;width:100%%;font-size:12.5px;min-width:560px}
  th,td{border:1px solid #999;padding:0 4px;height:26px;text-align:center}
  th{background:var(--soft);font-weight:700}
  td.d{width:44px;color:#777}
  .legend{font-size:12.5px;margin-top:10px;color:#555}
  .legend span{border-bottom:1px solid #999;min-width:110px;display:inline-block}
  @media print{
    @page{size:A4;margin:10mm}
    body{line-height:1.4}
    .crumb,header .tag,.printbar,h2.sec,.who,.app,.feat,details,.disclaimer,footer,.noprint{display:none!important}
    header{padding:0 0 4px}
    h1{font-size:15px;color:#000}
    .wrap{max-width:none;padding:0}
    .sheet{border:none;padding:0;overflow:visible}
    table{min-width:0;font-size:10.5px}
    th,td{height:6.6mm}
    .sheet .top{margin-bottom:4px;font-size:11px}
    .legend{font-size:9.5px;margin-top:4px}
    th{background:#eee!important;-webkit-print-color-adjust:exact;print-color-adjust:exact}
  }
"""

COUNTER_CSS = """
  .wrap{max-width:560px}
  .panel{margin:22px 0;border:1px solid var(--line);border-radius:18px;padding:20px;text-align:center;background:var(--soft)}
  .nums{display:flex;justify-content:center;gap:36px}
  .num b{display:block;font-size:44px;font-weight:800;color:var(--accent-dark);line-height:1.1;font-variant-numeric:tabular-nums}
  .num span{font-size:12.5px;color:var(--muted)}
  #tap{margin:18px auto 6px;width:100%%;max-width:340px;height:200px;border-radius:24px;border:none;background:#e9e3d8;color:#a59c8e;font-size:20px;font-weight:800;touch-action:manipulation;-webkit-user-select:none;user-select:none}
  #tap.on{background:var(--accent);color:#fff}
  #tap:active.on{transform:scale(.98)}
  .btns{display:flex;gap:10px;justify-content:center;margin-top:8px}
  .btns button{border:2px solid var(--accent);background:#fff;color:var(--accent-dark);font-weight:800;border-radius:999px;padding:10px 22px;font-size:15px}
  #start{background:var(--accent);color:#fff}
  #result{margin-top:14px;font-size:16px}
  #result strong{font-size:22px;color:var(--accent-dark)}
  h2.h{font-size:16px;color:var(--accent-dark);margin:26px 0 8px}
  .muted{font-size:13px;color:var(--muted);margin-top:12px}
  .dark{background:none;border:none;color:var(--muted);text-decoration:underline;font-size:13px;margin-top:10px}
  body.night{background:#120c0b;color:#a77a72}
  body.night .panel,body.night .app{background:#1c1312;border-color:#2c1f1d}
  body.night h1,body.night h2,body.night .num b,body.night #result strong,body.night .app a{color:#c98d83}
  body.night #tap{background:#2a1c1a;color:#6d4f4a}
  body.night #tap.on{background:#5a2a24;color:#e0b0a8}
  body.night .btns button{background:#1c1312;color:#c98d83;border-color:#5a2a24}
  body.night #start{background:#5a2a24}
"""

COUNTER_JS = """<script>var MSG={"done": "30秒で <strong>{n}回</strong>。1分あたり <strong>{m}回</strong> です。"};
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

COLORS = {
    "brand": ("#C8553D", "#5A2418"),   # 落ち着いた朱色（お守りの色）
    "jinzo": ("#F5BE3D", "#4A3B12"),
    "tonyo": ("#45A899", "#0E4A42"),
    "kojosen": ("#9B8CC4", "#3E3560"),
    "shinzo": ("#E37465", "#5C1F18"),
    "allergy": ("#7CB08A", "#2F5A3A"),
}

PAGES = []  # (path, lastmod)


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def crumbs_html(crumbs):
    parts = ['<a href="/">%s</a>' % SITE]
    for name, href in crumbs[:-1]:
        parts.append('<a href="%s">%s</a>' % (href, name))
    parts.append(crumbs[-1][0])
    return '<p class="crumb">' + " › ".join(parts) + "</p>"


def crumbs_ld(crumbs):
    items = [{"@type": "ListItem", "position": 1, "name": SITE, "item": BASE + "/"}]
    for i, (name, href) in enumerate(crumbs, start=2):
        items.append({"@type": "ListItem", "position": i, "name": name, "item": BASE + href})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def write_page(path, title, desc, h1, tag, body, crumbs=None, color="brand", extra_css="", extra_ld=None, scripts=""):
    accent, dark = COLORS[color]
    url = BASE + path
    lds = []
    if path == "/":
        lds.append({"@context": "https://schema.org", "@type": "Organization", "name": OPERATOR,
                    "alternateName": "Omamori Karte (Steelstyle K.K.)", "url": BASE + "/"})
        lds.append({"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE + "/", "inLanguage": "ja"})
    if crumbs:
        lds.append(crumbs_ld(crumbs))
    for x in (extra_ld or []):
        lds.append(x)
    ld_html = "\n".join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in lds)
    full_title = title if path == "/" else "%s｜%s" % (title, SITE)
    html = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta property="og:type" content="website">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:url" content="%(url)s">
<meta property="og:site_name" content="%(site)s">
<meta name="twitter:card" content="summary">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-S0J031RBH2"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-S0J031RBH2');</script>
%(ld)s
<style>%(css)s</style>
</head>
<body>
<div class="wrap">
  %(crumb)s
  <header>
    <h1>%(h1)s</h1>
    <p class="tag">%(tag)s</p>
  </header>
%(body)s
  <footer>
    <a href="/neko/">猫</a>·<a href="/inu/">犬</a>·<a href="/kodomo/">子ども</a>·<a href="/">%(site)s</a><br>
    <a href="%(base)s/pocket-tools-jp/privacy.html">プライバシーポリシー・お問い合わせ</a><br><br>
    運営: %(op)s｜最終更新 %(today)s
  </footer>
</div>
%(scripts)s
</body>
</html>
""" % dict(title=esc(full_title), desc=esc(desc), url=url, site=SITE, ld=ld_html,
           css=(CSS % dict(accent=accent, dark=dark)) + (extra_css % () if extra_css else ""),
           crumb=crumbs_html(crumbs) if crumbs else "", h1=h1, tag=tag, body=body,
           op=OPERATOR, today=TODAY, scripts=scripts, base=BASE)
    out = os.path.join(ROOT, path.strip("/").replace("/", os.sep), "index.html") if path != "/" else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    PAGES.append(path)


def cards(items):
    """items: (名前, href または None, 説明, 準備中の札 または None)"""
    out = ['  <ul class="cards">']
    for name, href, text, soon in items:
        label = '<a href="%s">%s</a>' % (href, name) if href else "<strong>%s</strong>" % name
        badge = '<span class="soon">%s</span>' % soon if soon else ""
        out.append("    <li>%s%s<br>%s</li>" % (label, badge, text))
    out.append("  </ul>")
    return "\n".join(out)


def sec(title):
    return '  <h2 class="sec">%s</h2>' % title


def faq(qas):
    html = "\n".join("  <details><summary>%s</summary><p>%s</p></details>" % (q, a) for q, a in qas)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in qas]}
    return html, ld


DOCTOR = {"neko": "獣医さん", "inu": "獣医さん", "kodomo": "主治医の先生"}
PET = {"neko": "猫さん", "inu": "わんちゃん"}
ANIMAL = {"neko": "猫", "inu": "犬", "kodomo": "子ども"}


# ---------- トップ ----------
def build_top():
    body = "\n".join([
        '  <div class="who">病院と病院のあいだの毎日を、診察で見せやすい形で残すための、記録アプリと道具を作っています。<br>記録は無料・広告なし・アカウント登録なし。診断や治療の助言はしません。</div>',
        sec("猫"),
        cards([
            ("猫の腎臓病", "/neko/jinzo/", "皮下点滴・お薬・体重・検査の数値の記録。記録表とアプリ（にゃん腎ノート）", None),
            ("猫の糖尿病", "/neko/tonyo/", "インスリンと血糖値の記録。記録表とアプリ（にゃん糖ノート）", None),
            ("猫の甲状腺機能亢進症", "/neko/kojosen/", "お薬・体重・検査の数値の記録。アプリ（にゃん甲ノート）", None),
            ("猫の呼吸数カウンター", "/neko/kokyusu/", "寝ているときの呼吸を30秒タップして数えます", None),
        ]),
        sec("犬"),
        cards([
            ("犬の心臓病", "/inu/shinzo/", "寝ているときの呼吸数・お薬・咳の記録。アプリ（わん心ノート）", None),
            ("犬の腎臓病", "/inu/jinzo/", "皮下点滴・ごはん・体重の記録。印刷できる記録表", None),
            ("犬の糖尿病", "/inu/tonyo/", "インスリンと血糖値の記録。印刷できる記録表", None),
            ("犬の呼吸数カウンター", "/inu/kokyusu/", "寝ているときの呼吸を30秒タップして数えます", None),
        ]),
        sec("子ども"),
        cards([
            ("子どもの食物アレルギー", "/kodomo/allergy/", "食べたもの・症状・負荷試験の記録。アプリ（アレルギーっ子ノート）", None),
        ]),
        sec("アプリ一覧"),
        cards([
            ("にゃん腎ノート", "/nyanjin/", "猫の腎臓病の記録アプリ", None),
            ("にゃん糖ノート", "/nyanto/", "猫の糖尿病の記録アプリ", None),
            ("にゃん甲ノート", "/nyanko/", "猫の甲状腺機能亢進症の記録アプリ", None),
            ("わん心ノート", "/wanshin/", "犬の心臓病の記録アプリ", None),
            ("アレルギーっ子ノート", "/arekko/", "子どもの食物アレルギーの記録アプリ", None),
        ]),
        sec("English"),
        cards([
            ("Kidney Notes for Cats", "/kidney-notes/", "CKD care log for cats", None),
            ("Heart Notes for Dogs", "/heart-notes/", "Heart disease log for dogs", None),
            ("Diabetes Notes for Cats", "/diabetes-notes/", "Insulin and glucose log for cats", None),
            ("Breathing Rate Counter", "/tools/breathing-counter/", "30-second tap counter", None),
        ]),
        '  <p class="disclaimer">%sのアプリと道具は、記録のためのものです。診断・治療・お薬の量の判断はしません。体調やお薬のことは、かかりつけの先生にご相談ください。</p>' % SITE,
    ])
    write_page("/", "おまもりカルテ｜猫・犬・子どもの毎日の記録を、診察で見せやすく",
               "腎臓病・糖尿病・甲状腺の猫、心臓病の犬、食物アレルギーの子ども。病院と病院のあいだの毎日を記録するアプリと、印刷できる記録表・呼吸数カウンター。記録は無料・広告なし。",
               "おまもりカルテ", "しっぽのある家族も、ない家族も。<br>毎日の記録を、診察のお守りに。", body)


# ---------- 動物ごとの入口 ----------
def build_animal_hubs():
    body = "\n".join([
        '  <div class="who">持病のある猫さんと暮らす方へ。おうちでの様子を、診察で伝えやすい形で残すための記録表・道具・アプリをまとめています。</div>',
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
        '  <div class="who">持病のあるわんちゃんと暮らす方へ。おうちでの様子を、診察で伝えやすい形で残すための記録表・道具・アプリをまとめています。</div>',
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
        '  <div class="who">持病のあるお子さんと暮らす保護者の方へ。毎日の様子を、受診のときに伝えやすい形で残すための記録アプリをまとめています。</div>',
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
    feats = "\n".join('  <div class="feat"><h3>%s</h3><p>%s</p></div>' % (a, b) for a, b in items)
    faq_html, faq_ld = faq(qas)
    parts = ['  <div class="who">%s</div>' % who,
             sec("おうちでつけておくと、診察で伝えやすいこと"), feats,
             '  <p class="disclaimer" style="margin-top:8px">全部をつける必要はありません。どれを優先するかは、%sに聞いてみてください。</p>' % DOCTOR[path.split("/")[1]]]
    if tools:
        parts += [sec("使える道具"), cards(tools)]
    if app:
        parts += [sec("アプリ"), '  <div class="app">%s</div>' % app]
    parts += [sec("よくある質問"), faq_html,
              '  <p class="disclaimer">このページは記録のしかたの紹介です。診断・治療・お薬や点滴の量の判断はしません。体調やお薬のことは、かかりつけの%sにご相談ください。</p>' % DOCTOR[path.split("/")[1]]]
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
    rows = "\n".join("      <tr><td class=\"d\">%d</td>%s</tr>" % (d, "<td></td>" * len(cols)) for d in range(1, 32))
    head = ("      <tr><th rowspan=\"2\">日</th>" + "".join('<th colspan="%d">%s</th>' % (n, t) for t, n in head_rows) + "</tr>\n      <tr>" + ths + "</tr>") if head_rows else ("      <tr><th>日</th>" + ths + "</tr>")
    faq_html, faq_ld = faq(qas)
    body = "\n".join([
        '  <div class="who">%s</div>' % who,
        '  <div class="printbar"><button type="button" onclick="window.print()">この記録表を印刷する（A4・1か月分）</button></div>',
        '  <div class="sheet">',
        '    <div class="top">名前 <span>&nbsp;</span>　　<span style="min-width:70px">&nbsp;</span> 年 <span style="min-width:50px">&nbsp;</span> 月</div>',
        "    <table>", head, rows, "    </table>",
        '    <p class="legend">%s</p>' % legend,
        "  </div>",
        sec("使い方"),
        '  <ol class="steps"><li>印刷して、点滴やお薬の道具の近くに置きます。</li><li>終わったら、その日の行に書き込みます。できなかった日は空欄のままで大丈夫です。</li><li>受診のときに、そのまま持っていくか、写真を撮って見せます。</li></ol>',
        '  <div class="app">%s</div>' % back,
        sec("よくある質問"), faq_html,
        '  <p class="disclaimer">この記録表は、記録のための道具です。量・回数・刺す場所の判断はしません。かならず、かかりつけの獣医さんの指示に従ってください。</p>',
    ])
    write_page(path, title, desc, h1, tag, body, crumbs=crumbs, color=color, extra_css=SHEET_CSS, extra_ld=[faq_ld])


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
def build_counters():
    for a in ("neko", "inu"):
        an, pet = ANIMAL[a], PET[a]
        app = ('毎日の回数を記録してグラフで見たいときは、犬の心臓病の記録アプリ <a href="/wanshin/">わん心ノート</a> を。暗い画面の夜用モードで数えて、そのまま記録できます。<br><a href="/inu/shinzo/">犬の心臓病の記録のまとめへ</a>'
               if a == "inu" else
               '猫の呼吸数を毎日記録できる専用アプリは、いま準備を検討しています。それまでは、数えた回数を日付と一緒にメモしておくと、診察で見せられます。<br><a href="/neko/">猫の持病と、おうちの記録へ</a>')
        qas = [("何回なら大丈夫ですか？", "目安はその子によって違います。かかりつけの獣医さんに確認してください。このページは数えるための道具で、回数の良し悪しは判断しません。"),
               ("起きているときに数えてもいいですか？", "ぐっすり寝ているときに数えます。起きているときや動いたあとは、回数が変わりやすくなります。"),
               ("数えた回数は保存されますか？", "このページには保存されません。日付と一緒にメモしておくか、記録アプリをお使いください。")]
        faq_html, faq_ld = faq(qas)
        body = "\n".join([
            '  <div class="panel">',
            '    <div class="nums">',
            '      <div class="num"><b id="count">0</b><span>タップした回数</span></div>',
            '      <div class="num"><b id="time">30</b><span>残り秒</span></div>',
            "    </div>",
            '    <button id="tap" type="button" disabled>呼吸1回ごとにタップ</button>',
            '    <div class="btns"><button id="start" type="button">はじめる（30秒）</button><button id="reset" type="button" hidden>やりなおす</button></div>',
            '    <p id="result" hidden></p>',
            '    <button id="dark" class="dark" type="button">画面を暗くする（夜用）</button>',
            "  </div>",
            '  <h2 class="h">%sの呼吸数の数え方</h2>' % an,
            '  <ol class="steps"><li>ぐっすり寝ているときに数えます（起きている・興奮しているときは避けます）。</li><li>胸やお腹が<strong>上がって下がる</strong>のを1回と数えます。</li><li>「はじめる」を押して、呼吸1回ごとに大きなボタンをタップします。30秒で止まり、2倍して1分あたりの回数を出します。</li></ol>',
            '  <p class="muted">どのくらいが目安かは、その子によって違います。かかりつけの獣医さんに確認しておくと安心です。このページは数えるための道具で、診断はしません。記録はこのページには保存されません。</p>',
            '  <div class="app">%s</div>' % app,
            '  <h2 class="h">よくある質問</h2>', faq_html,
        ])
        ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "%sの呼吸数カウンター" % an,
              "url": BASE + "/%s/kokyusu/" % a, "applicationCategory": "HealthApplication", "operatingSystem": "Any",
              "browserRequirements": "Requires JavaScript", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}, "inLanguage": "ja"}
        write_page("/%s/kokyusu/" % a,
            "%sの呼吸数カウンター｜寝ているときの呼吸を30秒で数える" % an,
            "寝ている%sの呼吸数を、ブラウザで30秒タップして数えるカウンター。1分あたりの回数を自動で計算します。数え方の手順つき。アプリのインストールは不要・無料です。" % an,
            "%sの呼吸数カウンター" % an, "寝ている%sの呼吸を、30秒タップして数えます。" % pet,
            body, crumbs=[(an, "/%s/" % a), ("呼吸数カウンター", "/%s/kokyusu/" % a)],
            color="shinzo", extra_css=COUNTER_CSS, extra_ld=[ld, faq_ld], scripts=COUNTER_JS)


# ---------- 既存ページの名前の書き換え（日本語ページのみ） ----------
JP_EXISTING = {
    "nyanjin/index.html": ("/neko/jinzo/", "猫の腎臓病の記録"),
    "nyanto/index.html": ("/neko/tonyo/", "猫の糖尿病の記録"),
    "nyanko/index.html": ("/neko/kojosen/", "猫の甲状腺の記録"),
    "wanshin/index.html": ("/inu/shinzo/", "犬の心臓病の記録"),
    "arekko/index.html": ("/kodomo/allergy/", "子どもの食物アレルギーの記録"),
    "tools/kokyu-counter/index.html": (None, None),
}


def rename_brand():
    n = 0
    for rel, (hub, hub_name) in JP_EXISTING.items():
        p = os.path.join(ROOT, rel.replace("/", os.sep))
        t = open(p, encoding="utf-8").read()
        o = t
        t = t.replace("ポケットツールズ", SITE)
        t = t.replace("Pocket Tools (Steelstyle K.K.)", "Omamori Karte (Steelstyle K.K.)")
        if hub and ('href="%s"' % hub) not in t:
            t = t.replace('<a href="/">%s</a>' % SITE, '<a href="%s">%s</a>·<a href="/">%s</a>' % (hub, hub_name, SITE), 1)
        if rel.startswith("tools/") and "/neko/kokyusu/" not in t:
            t = t.replace('<h2>数え方</h2>', '<p class="muted">猫と犬で分けたページもあります: <a href="/neko/kokyusu/">猫の呼吸数カウンター</a>／<a href="/inu/kokyusu/">犬の呼吸数カウンター</a></p>\n  <h2>数え方</h2>', 1)
        if t != o:
            open(p, "w", encoding="utf-8", newline="\n").write(t)
            n += 1
    return n


def write_sitemap_and_llms():
    keep = ["/nyanjin/", "/wanshin/", "/nyanto/", "/nyanko/", "/arekko/", "/tools/kokyu-counter/", "/tools/breathing-counter/",
            "/kidney-notes/for-vets.html", "/kidney-notes/", "/kidney-notes/privacy.html", "/heart-notes/", "/heart-notes/privacy.html",
            "/heart-notes/support.html", "/diabetes-notes/", "/diabetes-notes/privacy.html", "/diabetes-notes/support.html"]
    new = ["/"] + sorted(p for p in PAGES if p != "/")
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in new:
        lines.append("  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>" % (BASE, p, TODAY))
    for p in keep:
        lines.append("  <url><loc>%s%s</loc><lastmod>2026-11-18</lastmod></url>" % (BASE, p))
    lines.append("</urlset>")
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")

    lp = os.path.join(ROOT, "llms.txt")
    t = open(lp, encoding="utf-8").read()
    t = t.replace("# ポケットツールズ（Pocket Tools）", "# おまもりカルテ（Omamori Karte）")
    block = """## 記録のまとめ（猫・犬・子ども）
- [猫の腎臓病と、おうちの記録](%(b)s/neko/jinzo/): 診察で伝えやすい記録の項目と、皮下点滴の記録表。
- [猫の糖尿病と、おうちの記録](%(b)s/neko/tonyo/): インスリンと血糖値の記録のしかたと、記録表。
- [猫の甲状腺機能亢進症と、おうちの記録](%(b)s/neko/kojosen/): お薬・体重・検査の数値の記録。
- [犬の心臓病と、おうちの記録](%(b)s/inu/shinzo/): 寝ているときの呼吸数・お薬・咳の記録。
- [犬の腎臓病と、おうちの記録](%(b)s/inu/jinzo/): 記録の項目と、皮下点滴の記録表。
- [犬の糖尿病と、おうちの記録](%(b)s/inu/tonyo/): インスリンと血糖値の記録のしかたと、記録表。
- [子どもの食物アレルギーと、おうちの記録](%(b)s/kodomo/allergy/): 食べたもの・症状・負荷試験の記録。

## 印刷できる記録表・カウンター
- [猫の皮下点滴の記録表](%(b)s/neko/jinzo/hika-tenteki-kirokuhyo/) / [犬の皮下点滴の記録表](%(b)s/inu/jinzo/hika-tenteki-kirokuhyo/)
- [猫のインスリン注射の記録表](%(b)s/neko/tonyo/insulin-kirokuhyo/) / [犬のインスリン注射の記録表](%(b)s/inu/tonyo/insulin-kirokuhyo/)
- [猫の呼吸数カウンター](%(b)s/neko/kokyusu/) / [犬の呼吸数カウンター](%(b)s/inu/kokyusu/)

""" % dict(b=BASE)
    if "## 記録のまとめ（猫・犬・子ども）" not in t:
        t = t.replace("## 日本語のアプリ", block + "## 日本語のアプリ", 1)
    t = re.sub(r"最終更新 \d{4}-\d{2}-\d{2}", "最終更新 " + TODAY, t)
    open(lp, "w", encoding="utf-8", newline="\n").write(t)


if __name__ == "__main__":
    build_top()
    build_animal_hubs()
    build_disease_hubs()
    build_sheets()
    build_counters()
    renamed = rename_brand()
    write_sitemap_and_llms()
    print("作ったページ: %d / 名前を直した既存ページ: %d" % (len(PAGES), renamed))
    for p in PAGES:
        print(" ", p)
