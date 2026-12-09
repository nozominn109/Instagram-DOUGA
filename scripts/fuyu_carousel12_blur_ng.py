"""カルーセル「冬休みの宿題どこまでOK？」12枚版（v3：今ある絵を切り抜いて使い回す）。

12/9 希さん（計画側から）：1枚1場面・12枚・吹き出しは1枚に最大2つ（同じ人の長いセリフを2つに分けたものは1つと数える）。
文字は1回目の約1.5倍、黒で太く。吹き出しは漫画の形（白い楕円・細い黒線・しっぽを口元へ・名札なし）。心の声は雲。
絵はKlingで作り直さず、1回目の8枚（output/fuyu_carousel/keyframes/*_orig.png）を切り抜いて使う。
窓の外のスカイツリー・ビルは、画面から外すか、吹き出しで隠すか、ぼかして空の色にする（住む場所を特定しない）。
台本はコンサルの方の原文のまま。
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from render import FONT_B, FONT_XB, INK, font
from short_ai_ok import small_logo

ROOT = Path(__file__).resolve().parents[1]
KF = ROOT / "output" / "fuyu_carousel" / "keyframes"
OUT = ROOT / "output" / "fuyu_carousel" / "slides12"
W, H = 1080, 1350
BLUE, PINK = (90, 110, 170), (236, 92, 108)
LINE = (40, 36, 36)
FS = 60  # 1回目（40）の1.5倍

# keyframes/*.png（1080×1350）は *_orig.png（1507×2000）を幅いっぱいで4:5に切ったもの。その切り位置（上からの割合）
OFS = {"1_kitchen": 0.35, "2_living": 0.3, "3_papa": 0.35, "4_shagamu": 0.4, "5_tablet": 0.55,
       "6_kazoku": 0.4, "7_card": 0.3, "8_egao": 1.0}
# 窓の外（スカイツリー・ビル）をぼかす四角（keyframes の座標）
WIN = {"1_kitchen": [(0, 120, 495, 500)],
       "2_living": [(0, 0, 560, 450), (0, 450, 170, 620)],
       "3_papa": [(0, 80, 610, 470), (0, 470, 160, 600), (380, 300, 620, 600)],
       "4_shagamu": [(0, 80, 480, 450), (0, 450, 120, 620), (400, 100, 500, 600)],
       "5_tablet": [(0, 40, 600, 280), (520, 280, 620, 450), (0, 280, 110, 500)],
       "6_kazoku": [(0, 40, 660, 300), (0, 310, 120, 600)],
       "7_card": [(0, 40, 700, 370), (440, 370, 600, 450), (0, 370, 180, 600)],
       "8_egao": [(0, 40, 660, 270), (420, 270, 640, 390), (0, 270, 220, 420)]}


def base(name):
    """元の大きい絵を、keyframes と同じ座標で使える大きさ（1080幅）の大きな画像にして、窓をぼかす。"""
    im = Image.open(KF / f"{name.split('_')[0]}_orig.png").convert("RGB")
    sw, sh = im.size
    s = W / sw
    im = im.resize((W, round(sh * s)), Image.LANCZOS)
    oy = round((round(sh * s) - H) * OFS[name])
    for x0, y0, x1, y1 in WIN.get(name, []):
        y0, y1 = y0 + oy, y1 + oy
        bl = im.filter(ImageFilter.GaussianBlur(28))
        sky = Image.new("RGB", im.size, (214, 230, 246))
        bl = Image.blend(bl, sky, 0.35)
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).rectangle((x0, y0, x1, y1), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(18))
        im = Image.composite(bl, im, m)
    return im, oy


def crop(name, x0, y0, w):
    """keyframes の座標で (x0, y0) から幅 w の4:5を切り抜いて 1080×1350 に。上が絵の外なら、空の色をのばしてうめる。"""
    im, oy = base(name)
    big = Image.open(KF / f"{name.split('_')[0]}_orig.png")
    h = w * 5 / 4
    # 拡大しすぎると荒れるので、元の大きい絵から直接切る
    sw, sh = big.size
    s = sw / W
    src = big.convert("RGB")
    # ぼかし入りの base と同じ見た目にするため、base を元の大きさに戻して使う
    src = im.resize((sw, round(im.height * s)), Image.LANCZOS)
    sx0, sy0, sw2 = x0 * s, (y0 + oy) * s, w * s
    sh2 = sw2 * 5 / 4
    out = Image.new("RGB", (round(sw2), round(sh2)))
    top = max(0, -sy0)
    if top > 0:
        strip = src.crop((round(sx0), 0, round(sx0 + sw2), 50)).resize((round(sw2), round(top) + 60), Image.BICUBIC)
        out.paste(strip.filter(ImageFilter.GaussianBlur(20)), (0, 0))
    part = src.crop((round(sx0), round(max(0, sy0)), round(sx0 + sw2), round(sy0 + sh2)))
    out.paste(part, (0, round(top)))
    return out.resize((W, H), Image.LANCZOS).convert("RGBA")


def to_out(pt, x0, y0, w):
    k = W / w
    return ((pt[0] - x0) * k, (pt[1] - y0) * k)


def text_size(lines, size):
    f = font(size, FONT_XB)
    return f, max(int(f.getlength(s)) for s in lines), int(size * 1.28)


def tail_points(cx, cy, rx, ry, tx, ty, width=34, max_len=150, gap=70):
    ang = math.atan2(ty - cy, tx - cx)
    ex, ey = cx + rx * 0.93 * math.cos(ang), cy + ry * 0.93 * math.sin(ang)
    dist = math.hypot(tx - ex, ty - ey)
    ln = max(40, min(max_len, dist - gap))
    px, py = ex + ln * math.cos(ang), ey + ln * math.sin(ang)
    nx, ny = -math.sin(ang), math.cos(ang)
    return [(ex + nx * width / 2, ey + ny * width / 2), (px, py), (ex - nx * width / 2, ey - ny * width / 2)]


def speech(im, lines, cx, cy, mouth=None, size=FS, fill=(255, 255, 255, 252), max_len=150):
    f, tw, lh = text_size(lines, size)
    rx = tw / 2 / 0.80 + 30
    ry = lh * len(lines) / 2 / 0.72 + 20
    d = ImageDraw.Draw(im)
    if mouth:
        pts = tail_points(cx, cy, rx, ry, *mouth, max_len=max_len)
        d.polygon(pts, fill=fill)
        d.line([pts[0], pts[1], pts[2]], fill=LINE, width=4)
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=fill, outline=LINE, width=4)
    if mouth:
        d.polygon([pts[0], pts[1], pts[2]], fill=fill)
        d.line([pts[0], pts[1]], fill=LINE, width=4)
        d.line([pts[2], pts[1]], fill=LINE, width=4)
    y0 = cy - lh * len(lines) / 2
    for i, s in enumerate(lines):
        d.text((cx, y0 + lh * i + lh / 2), s, font=f, fill=INK, anchor="mm")


def thought(im, lines, cx, cy, head, size=FS - 6):
    f, tw, lh = text_size(lines, size)
    rx, ry = tw / 2 + 56, lh * len(lines) / 2 + 46
    d = ImageDraw.Draw(im)
    bumps = [(cx + rx * math.cos(2 * math.pi * i / 18), cy + ry * math.sin(2 * math.pi * i / 18), 40 if i % 2 else 48)
             for i in range(18)]
    for bx, by, r in bumps:
        d.ellipse((bx - r - 4, by - r - 4, bx + r + 4, by + r + 4), fill=LINE)
    d.ellipse((cx - rx - 4, cy - ry - 4, cx + rx + 4, cy + ry + 4), fill=LINE)
    for bx, by, r in bumps:
        d.ellipse((bx - r, by - r, bx + r, by + r), fill=(255, 255, 255, 252))
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(255, 255, 255, 252))
    ang = math.atan2(head[1] - cy, head[0] - cx)
    sx, sy = cx + (rx + 40) * math.cos(ang), cy + (ry + 40) * math.sin(ang)
    for k, r in enumerate((24, 17, 11)):
        px, py = sx + (34 + k * 48) * math.cos(ang), sy + (34 + k * 48) * math.sin(ang)
        d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 255, 255, 252), outline=LINE, width=4)
    y0 = cy - lh * len(lines) / 2
    for i, s in enumerate(lines):
        d.text((cx, y0 + lh * i + lh / 2), s, font=f, fill=INK, anchor="mm")


def scene(name, x0, y0, w):
    return crop(name, x0, y0, w), (lambda p: to_out(p, x0, y0, w))


def s01():
    im, _ = scene("1_kitchen", 0, 0, 1080)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 990, W - 50, 1310), 44, fill=(255, 252, 246, 240), outline=(240, 170, 150), width=6)
    y = 1012
    for txt, size, col in [("子どものAIルール", 56, BLUE), ("冬休みの宿題", 100, PINK), ("どこまでOK？", 76, BLUE)]:
        d.text((W / 2, y + size / 2), txt, font=font(size, FONT_XB), fill=col, anchor="mm",
               stroke_width=4, stroke_fill=(255, 255, 255))
        y += size + 18
    im.alpha_composite(small_logo(), (30, 30))
    return im


def s02():
    im, P = scene("2_living", 0, -520, 1080)
    speech(im, ["お正月のこと調べる宿題、", "AIでやっていい？"], 540, 170, P((360, 570)), size=54, max_len=120)
    speech(im, ["えっ？", "宿題にAI？"], 800, 470, P((650, 350)), max_len=60)
    return im


def s03():
    im, P = scene("2_living", 380, -180, 560)
    speech(im, ["ゆいちゃんも使ってるって", "言ってたよ！"], 540, 150, (60, 1350), size=54, max_len=0)
    thought(im, ["便利なのはわかるけど、", "自分で考えなくならないかな…？"], 540, 430, P((650, 230)), size=46)
    return im


def s04():
    im, P = scene("3_papa", 0, -650, 1080)
    papa, aina = P((290, 570)), P((750, 330))
    speech(im, ["宿題にAIはダメって", "言っとけば？"], 370, 130, papa, size=50, max_len=110)
    speech(im, ["でも、これからAIを", "使う時代だよ？"], 730, 360, aina, size=50, max_len=60)
    speech(im, ["禁止するだけじゃ、正しい使い方も", "覚えられないんじゃない？"], 540, 600, aina, size=46, max_len=60)
    return im


def s05():
    im, P = scene("4_shagamu", 0, -420, 1080)
    rina, aina = P((330, 570)), P((590, 570))
    speech(im, ["ねえ、AIで宿題の", "何をしたいの？"], 700, 160, aina, max_len=150)
    speech(im, ["わからないことを", "教えてほしいだけだよ！"], 400, 470, rina, size=54, max_len=110)
    return im


def s06():
    im, P = scene("4_shagamu", 20, 60, 600)
    rina = P((330, 570))
    speech(im, ["そっか！じゃあ、答えを教えて", "もらうんじゃなくて、"], 540, 120, (1080, 600), size=50, max_len=0)
    speech(im, ["ヒントをもらうのはどう？"], 560, 320, (1080, 600), size=50, max_len=0)
    speech(im, ["それなら自分でも", "考えられそう！"], 740, 560, rina, size=56, max_len=80)
    return im


def s07():
    im, P = scene("5_tablet", 0, -420, 1080)
    aina = P((460, 500))
    speech(im, ["AIにこう", "お願いしてみよう！"], 420, 170, aina, max_len=170)
    d = ImageDraw.Draw(im)
    cx0, cy0, cx1, cy1 = 520, 330, 1060, 560
    d.rounded_rectangle((cx0 + 6, cy0 + 8, cx1 + 6, cy1 + 8), 24, fill=(90, 70, 60, 60))
    d.rounded_rectangle((cx0, cy0, cx1, cy1), 24, fill=(255, 255, 255, 250), outline=LINE, width=4)
    d.text((cx0 + 24, cy0 + 18), "AIへのお願い", font=font(30, FONT_XB), fill=(110, 110, 130))
    for i, s in enumerate(["答えは教えないで、", "ヒントを1つずつ出して"]):
        d.text((cx0 + 24, cy0 + 70 + i * 70), s, font=font(44, FONT_XB), fill=INK)
    return im


def s08():
    im, P = scene("5_tablet", 140, 250, 800)
    tab, rina = P((550, 1130)), P((660, 550))
    speech(im, ["あっ！おせち料理！", "なんで食べるんだろう？"], 520, 130, rina, size=54, max_len=60)
    speech(im, ["お正月って聞くと、どんなことを", "思い浮かべるかな？"], 540, 960, tab, size=48, fill=(214, 236, 252, 252),
           max_len=90)
    return im


def s09():
    im, P = scene("6_kazoku", 0, -430, 1080)
    papa, aina = P((280, 540)), P((800, 560))
    speech(im, ["これならAIを使っても、", "自分で考えられそうだね！"], 560, 140, aina, size=54, max_len=140)
    speech(im, ["じゃあ、安心して使えるルールを", "みんなで決めようか！"], 520, 420, papa, size=48, max_len=120)
    return im


def s10():
    im, P = scene("6_kazoku", 260, 0, 640)
    rina = P((500, 580))
    speech(im, ["答えを", "そのまま書かない！"], 560, 170, rina, max_len=150)
    speech(im, ["いいね！", "ほかには？"], 840, 1180, (1080, 700), size=54, max_len=0)
    return im


def s11():
    im, P = scene("7_card", 0, -330, 1080)
    papa, rina = P((340, 520)), P((740, 580))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 40, 30, W - 40, 400
    d.rounded_rectangle((x0 + 6, y0 + 8, x1 + 6, y1 + 8), 30, fill=(120, 80, 80, 60))
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=(255, 238, 243, 250), outline=(236, 140, 160), width=6)
    d.text((W / 2, y0 + 62), "わが家のAIルール", font=font(60, FONT_XB), fill=PINK, anchor="mm")
    for i, s in enumerate(["① 使う場所と時間を決める", "② 答えは丸写しせず、ヒントをもらう", "③ 困ったときはパパ・ママに相談する"]):
        d.text((x0 + 44, y0 + 128 + i * 80), s, font=font(46, FONT_B), fill=INK)
    speech(im, ["これなら", "守れそう！"], 830, 590, rina, size=56, max_len=90)
    speech(im, ["みんなで決めた", "約束だからね！"], 260, 590, papa, size=56, max_len=90)
    return im


def s12():
    im, P = scene("8_egao", 0, -330, 1080)
    papa, aina = P((310, 380)), P((690, 370))
    speech(im, ["AIを使わせないことより、AIとの", "付き合い方を教えることが大切なんだね！"], 540, 140, aina, size=40, max_len=140)
    speech(im, ["親も一緒に", "学んでいかないとな！"], 300, 420, papa, size=50, max_len=90)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 1110, W - 30, 1330), 40, fill=(255, 252, 246, 242), outline=(240, 170, 150), width=6)
    d.text((W / 2, 1180), "禁止するより、一緒に考える。", font=font(70, FONT_XB), fill=PINK, anchor="mm",
           stroke_width=3, stroke_fill=(255, 255, 255))
    d.text((W / 2, 1272), "冬休み前に、親子でAIルールを決めてみてね！", font=font(42, FONT_B), fill=BLUE, anchor="mm")
    return im


SLIDES = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for p in OUT.glob("*.jpg"):
        p.unlink()
    for i, fn in enumerate(SLIDES, 1):
        fn().convert("RGB").save(OUT / f"{i:02d}.jpg", quality=95)
    print("wrote", OUT, len(SLIDES))


if __name__ == "__main__":
    main()
