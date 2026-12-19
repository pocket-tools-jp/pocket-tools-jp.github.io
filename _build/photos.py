# -*- coding: utf-8 -*-
"""ページに入れる写真（PIXTA 定額プラン・Mサイズ）。
元データは Dropbox/ClaudeSync/work/app-growth/pixta-omamori/（公開リポジトリには元データを入れない）。
convert(): 元データ → img/photo/*.webp（1200x675）。 path: (ファイル名, PIXTA番号, 作者, alt, 差し込む見出しの語 or None=先頭, 縦の切り出し位置 0〜1)
"""
import glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.expanduser("~/Dropbox/ClaudeSync/work/app-growth/pixta-omamori")
PHOTOS = {
    "/neko/": ("neko-sofa", "142912182", "", "ソファの上で眠る猫", None, .4),
    "/inu/": ("inu-shiba", "140865976", "", "部屋でくつろぐ柴犬", None, .5),
    "/kodomo/": ("kodomo-shokuji", "112492666", "", "食卓でお皿のごはんを食べる子ども", None, .5),
    "/kodomo/rinyushoku/": ("rinyushoku-te", "141939427", "", "離乳食の器とスプーンを持つ手", None, .5),
    "/kodomo/allergy/": ("allergy-shokuzai", "77396163", "", "小麦粉、牛乳、えび、そば、落花生、卵、かにの食材", None, .5),
    "/neko/kokyusu/": ("neko-neru", "143994133", "", "横になって眠る猫", "測り方", .5),
    "/inu/kokyusu/": ("inu-neru", "19763906", "", "カーペットの上で眠る柴犬", "測り方", .5),
    "/inu/shinzo/": ("inu-choshin", "99385080", "", "動物病院で聴診を受ける犬", "検査", .5),
    "/neko/insuiryo/": ("neko-mizu", "142416102", "", "ガラスの器から水を飲む猫", None, .5),
    "/neko/taiju/": ("neko-taiju", "9538601", "", "体重計に乗る猫", "体重の量り方", .4),
    "/neko/jinzo/": ("neko-hai", "132290063", "", "毛布のそばで休む灰色の猫", None, .5),
    "/neko/jinzo/gohan-kirokuhyo/": ("neko-gohan", "121563730", "", "器からごはんを食べる猫", None, .5),
    "/neko/oshikko/": ("neko-toilet", "97639100", "", "猫のトイレを掃除する手", None, .5),
    "/inu/jinzo/gohan-kirokuhyo/": ("inu-gohan", "122784783", "", "器からごはんを食べる犬", None, .5),
    "/inu/kusuri/": ("inu-te", "141948192", "", "手から食べものをもらう犬", None, .5),
}


def convert():
    from PIL import Image, ImageOps
    os.makedirs(os.path.join(ROOT, "img", "photo"), exist_ok=True)
    for path, (name, pid, _a, _alt, _b, pos) in PHOTOS.items():
        src = glob.glob(os.path.join(SRC, "*%s*.jp*g" % pid))
        if not src:
            print("なし", pid, path)
            continue
        im = ImageOps.fit(Image.open(src[0]).convert("RGB"), (1200, 675), Image.LANCZOS, centering=(.5, pos))
        out = os.path.join(ROOT, "img", "photo", name + ".webp")
        im.save(out, "WEBP", quality=78, method=6)
        print(name, os.path.getsize(out) // 1024, "KB")


def insert(path, body):
    p = PHOTOS.get(path)
    if not p or not os.path.exists(os.path.join(ROOT, "img", "photo", p[0] + ".webp")):
        return body
    top = p[4] is None
    fig = ('<figure class="photo"><img src="/img/photo/%s.webp" width="1200" height="675" alt="%s"%s></figure>\n'
           % (p[0], p[3], ' fetchpriority="high"' if top else ' loading="lazy"'))
    if top:
        return fig + body
    m = next((x for x in re.finditer(r"<h2[^>]*>.*?</h2>", body, re.S) if p[4] in x.group()), None)
    if not m:
        raise SystemExit("写真の差し込み先が見つかりません: %s %s" % (path, p[4]))
    e = m.end()
    return body[:e] + "\n" + fig + body[e:]


if __name__ == "__main__":
    convert()
