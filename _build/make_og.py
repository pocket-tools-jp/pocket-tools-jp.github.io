# -*- coding: utf-8 -*-
"""共有用の画像（img/og.png）の元になる _build/og.html を作る。
使い方: python -I -X utf8 _build/make_og.py のあと、Chrome で 1200x630 の画面写真を撮って img/og.png に保存する。
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
b = open(os.path.join(HERE, "build.py"), encoding="utf-8").read()
sprite = re.search(r'SPRITE = """(.*?)"""', b, re.S).group(1)


def fb(o, ink, face, cls):
    return ('<span class="fb %s" style="--o:%s;--ink:%s"><svg viewBox="0 0 100 100"><use href="#face-%s"/></svg></span>'
            % (cls, o, ink, face))


html = """<!doctype html><html lang="ja"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@500;700&display=swap">
<style>*{margin:0;padding:0;box-sizing:border-box}html,body{width:1200px;height:630px;overflow:hidden}
body{background:#fff;color:#4A3F35;font-family:"Zen Maru Gothic",sans-serif;position:relative}
.sprite{position:absolute;width:0;height:0}
.blob{position:absolute;right:40px;top:70px;width:500px;height:520px;background:#FDEBD6;border-radius:47% 53% 44% 56%/56% 46% 54% 44%}
.phone{position:absolute;width:236px;border-radius:30px;border:8px solid #fff;background:#fff;overflow:hidden;aspect-ratio:540/800;box-shadow:0 26px 44px -24px rgba(140,90,30,.55),0 0 0 1px #EFE6D8}
.phone img{display:block;width:100%;margin-top:-33%}
.p1{right:300px;top:150px}.p2{right:70px;top:70px}
.fb{position:absolute;display:grid;place-items:center;border-radius:50%;background:var(--o);box-shadow:0 0 0 6px #fff}
.fb svg{width:74%;height:74%}
.f1{width:84px;height:84px;right:500px;top:80px}.f2{width:74px;height:74px;right:40px;top:400px}.f3{width:64px;height:64px;right:250px;top:520px}
.copy{position:absolute;left:72px;top:150px;width:560px}
.k{color:#D9772B;font-weight:700;font-size:26px;letter-spacing:.04em}
h1{font-weight:700;font-size:58px;line-height:1.45;letter-spacing:.03em;margin-top:14px}
.logo{position:absolute;left:72px;bottom:64px;display:flex;align-items:center;gap:14px;font-weight:700;font-size:38px;letter-spacing:.05em}
.logo svg{width:30px}
</style></head><body>""" + sprite + """
<div class="blob"></div>
<div class="phone p2"><img src="/img/app/wanshin-1.webp"></div>
<div class="phone p1"><img src="/img/app/nyanjin-1.webp"></div>
""" + fb("#F5BE3D", "#4A3B12", "cat", "f1") + fb("#E37465", "#5C1F18", "dog", "f2") + fb("#7CB08A", "#2F5A3A", "sprout", "f3") + """
<div class="copy"><p class="k">病院と病院のあいだの、おうちケア記録</p><h1>おうちの看病を、<br>診察で見せられる<br>記録に。</h1></div>
<div class="logo"><svg viewBox="0 0 100 150" style="--o:#F4A259;--cord:#B5672A"><use href="#omamori"/><path d="M37 86H63M37 102H63M37 118H54" style="fill:none;stroke:#fff;stroke-width:6;stroke-linecap:round"/></svg>おまもりカルテ</div>
</body></html>"""
open(os.path.join(HERE, "og.html"), "w", encoding="utf-8", newline="\n").write(html)
print("og.html を書き出しました")
