"""カルーセル「冬休みの宿題どこまでOK？」8枚（4:5・1080×1350）を仕上げる。【漫画の吹き出し版】

絵は Kling Image 4.0 で作り（文字なし）、3:4 から 4:5 に切ったもの（output/fuyu_carousel/keyframes/）。
12/9 希さん（計画側から）：吹き出しを漫画の形に。白い楕円＋細い黒線、しっぽを話す人の口元へ、名札なし、
心の声はもくもくの雲＋小さな丸3つ、文字は黒で大きく太め、1つの吹き出しは2行まで（長いセリフは同じ人の吹き出しを2つに分ける）。
吹き出しは人物の顔や手にかからない上のほうへ。必要なら絵を下にずらす（上は空・壁をのばしてうめる）。
台本はコンサルの方の原文のまま（言いかえ・削りなし）。前の版は scripts/fuyu_carousel_v1.py。
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from render import FONT_B, FONT_XB, INK, font
from short_ai_ok import small_logo

ROOT = Path(__file__).resolve().parents[1]
KF = ROOT / "output" / "fuyu_carousel" / "keyframes"
OUT = ROOT / "output" / "fuyu_carousel" / "slides"
W, H = 1080, 1350
BLUE, PINK = (90, 110, 170), (236, 92, 108)
LINE = (40, 36, 36)
FS = 40  # 吹き出しの文字の大きさ


def load(name, dy=0):
    """絵を dy だけ下にずらす。上のすき間は、絵のいちばん上の帯をのばしてぼかしてうめる。"""
    im = Image.open(KF / f"{name}.png").convert("RGBA").resize((W, H))
    if dy <= 0:
        return im
    out = Image.new("RGBA", (W, H))
    top = im.crop((0, 0, W, 60)).resize((W, dy + 40), Image.BICUBIC).filter(ImageFilter.GaussianBlur(12))
    out.paste(top, (0, 0))
    out.paste(im.crop((0, 0, W, H - dy)), (0, dy))
    return out


def text_size(lines, size):
    f = font(size, FONT_XB)
    return f, max(int(f.getlength(s)) for s in lines), int(size * 1.3)


def tail_points(cx, cy, rx, ry, tx, ty, width=26, max_len=140, gap=60):
    """楕円のふちから口元へ向かうしっぽ（細い三角）。口元の gap 手前で止める。"""
    ang = math.atan2(ty - cy, tx - cx)
    ex, ey = cx + rx * 0.92 * math.cos(ang), cy + ry * 0.92 * math.sin(ang)
    dist = math.hypot(tx - ex, ty - ey)
    ln = max(30, min(max_len, dist - gap))
    px, py = ex + ln * math.cos(ang), ey + ln * math.sin(ang)
    nx, ny = -math.sin(ang), math.cos(ang)
    return [(ex + nx * width / 2, ey + ny * width / 2), (px, py), (ex - nx * width / 2, ey - ny * width / 2)]


def speech(im, lines, cx, cy, mouth=None, size=FS, fill=(255, 255, 255, 250), max_len=140):
    """白い楕円の吹き出し（細い黒線）。cx, cy は中心。mouth=(x,y) に向けてしっぽ。"""
    f, tw, lh = text_size(lines, size)
    rx = tw / 2 / 0.78 + 26
    ry = lh * len(lines) / 2 / 0.70 + 18
    d = ImageDraw.Draw(im)
    if mouth:
        pts = tail_points(cx, cy, rx, ry, *mouth, max_len=max_len)
        d.polygon(pts, fill=fill, outline=LINE, width=4)
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=fill, outline=LINE, width=4)
    if mouth:  # しっぽの根もとの線を消す
        d.polygon([pts[0], pts[1], pts[2]], fill=fill)
        d.line([pts[0], pts[1]], fill=LINE, width=4)
        d.line([pts[2], pts[1]], fill=LINE, width=4)
    y0 = cy - lh * len(lines) / 2
    for i, s in enumerate(lines):
        d.text((cx, y0 + lh * i + lh / 2), s, font=f, fill=INK, anchor="mm")
    return rx, ry


def thought(im, lines, cx, cy, head, size=FS - 4):
    """心の声：もくもくの雲＋小さな丸3つ。"""
    f, tw, lh = text_size(lines, size)
    rx = tw / 2 + 50
    ry = lh * len(lines) / 2 + 40
    d = ImageDraw.Draw(im)
    bumps = []
    n = 16
    for i in range(n):
        a = 2 * math.pi * i / n
        bx, by = cx + rx * math.cos(a), cy + ry * math.sin(a)
        r = 34 if i % 2 else 40
        bumps.append((bx, by, r))
    for bx, by, r in bumps:
        d.ellipse((bx - r - 4, by - r - 4, bx + r + 4, by + r + 4), fill=LINE)
    d.ellipse((cx - rx - 4, cy - ry - 4, cx + rx + 4, cy + ry + 4), fill=LINE)
    for bx, by, r in bumps:
        d.ellipse((bx - r, by - r, bx + r, by + r), fill=(255, 255, 255, 250))
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(255, 255, 255, 250))
    # 頭へ向かう小さな丸3つ
    ang = math.atan2(head[1] - cy, head[0] - cx)
    sx, sy = cx + (rx + 30) * math.cos(ang), cy + (ry + 30) * math.sin(ang)
    for k, r in enumerate((20, 14, 9)):
        px, py = sx + (28 + k * 40) * math.cos(ang), sy + (28 + k * 40) * math.sin(ang)
        d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 255, 255, 250), outline=LINE, width=4)
    y0 = cy - lh * len(lines) / 2
    for i, s in enumerate(lines):
        d.text((cx, y0 + lh * i + lh / 2), s, font=f, fill=INK, anchor="mm")


def slide1():
    im = load("1_kitchen")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 1010, W - 50, 1310), 44, fill=(255, 252, 246, 238), outline=(240, 170, 150), width=6)
    y = 1035
    for txt, size, col in [("子どものAIルール", 50, BLUE), ("冬休みの宿題", 92, PINK), ("どこまでOK？", 70, BLUE)]:
        d.text((W / 2, y + size / 2), txt, font=font(size, FONT_XB), fill=col, anchor="mm",
               stroke_width=4, stroke_fill=(255, 255, 255))
        y += size + 22
    im.alpha_composite(small_logo(), (30, 30))
    return im


def slide2():
    dy = 200
    im = load("2_living", dy)
    rina, aina = (360, 570 + dy), (650, 350 + dy)
    speech(im, ["お正月のこと調べる宿題、", "AIでやっていい？"], 320, 100, rina, max_len=170)
    speech(im, ["えっ？", "宿題にAI？"], 900, 120, aina, max_len=170)
    speech(im, ["ゆいちゃんも使ってるって", "言ってたよ！"], 300, 320, rina, max_len=170)
    thought(im, ["便利なのはわかるけど、", "自分で考えなくならないかな…？"], 690, 1225, (720, 980), size=32)
    return im


def slide3():
    dy = 380
    im = load("3_papa", dy)
    papa, aina = (290, 570 + dy), (750, 330 + dy)
    speech(im, ["宿題にAIはダメって", "言っとけば？"], 250, 110, papa, max_len=150)
    speech(im, ["でも、これからAIを", "使う時代だよ？"], 800, 110, aina, max_len=100)
    speech(im, ["禁止するだけじゃ、正しい使い方も", "覚えられないんじゃない？"], 650, 330, aina, size=36, max_len=120)
    return im


def slide4():
    dy = 260
    im = load("4_shagamu", dy)
    rina, aina = (330, 570 + dy), (590, 570 + dy)
    speech(im, ["ねえ、AIで宿題の", "何をしたいの？"], 800, 85, aina, max_len=90)
    speech(im, ["わからないことを", "教えてほしいだけだよ！"], 280, 200, rina, max_len=90)
    speech(im, ["そっか！じゃあ、答えを", "教えてもらうんじゃなくて、"], 770, 320, aina, size=36, max_len=90)
    speech(im, ["ヒントをもらうのはどう？"], 780, 495, aina, size=36, max_len=60)
    speech(im, ["それなら自分でも", "考えられそう！"], 250, 590, rina, size=36, max_len=60)
    return im


def slide5():
    im = load("5_tablet")
    aina, rina, tab = (460, 500), (660, 550), (550, 1130)
    speech(im, ["AIにこう", "お願いしてみよう！"], 250, 140, aina, max_len=200)
    d = ImageDraw.Draw(im)
    # お願いのカード（短く2行）
    cx0, cy0, cx1, cy1 = 600, 40, 1050, 200
    d.rounded_rectangle((cx0 + 5, cy0 + 6, cx1 + 5, cy1 + 6), 22, fill=(90, 70, 60, 60))
    d.rounded_rectangle((cx0, cy0, cx1, cy1), 22, fill=(255, 255, 255, 248), outline=LINE, width=3)
    d.text((cx0 + 22, cy0 + 18), "AIへのお願い", font=font(24, FONT_XB), fill=(110, 110, 130))
    for i, s in enumerate(["答えは教えないで、", "ヒントを1つずつ出して"]):
        d.text((cx0 + 22, cy0 + 56 + i * 46), s, font=font(36, FONT_XB), fill=INK)
    speech(im, ["お正月って聞くと、どんなことを", "思い浮かべるかな？"], 540, 1005, tab, fill=(214, 236, 252, 250), size=36)
    speech(im, ["あっ！おせち料理！", "なんで食べるんだろう？"], 800, 330, rina)
    return im


def slide6():
    dy = 300
    im = load("6_kazoku", dy)
    papa, rina, aina = (280, 540 + dy), (500, 580 + dy), (800, 560 + dy)
    speech(im, ["これならAIを使っても、", "自分で考えられそうだね！"], 780, 95, aina, size=38, max_len=120)
    speech(im, ["じゃあ、安心して使えるルールを", "みんなで決めようか！"], 330, 240, papa, size=36, max_len=200)
    speech(im, ["答えをそのまま書かない！"], 650, 420, rina, size=36, max_len=120)
    speech(im, ["いいね！ほかには？"], 840, 565, aina, size=36, max_len=40)
    return im


def slide7():
    dy = 200
    im = load("7_card", dy)
    papa, rina = (340, 520 + dy), (740, 580 + dy)
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 60, 30, W - 60, 360
    d.rounded_rectangle((x0 + 6, y0 + 8, x1 + 6, y1 + 8), 30, fill=(120, 80, 80, 60))
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=(255, 238, 243, 248), outline=(236, 140, 160), width=6)
    d.text((W / 2, y0 + 56), "わが家のAIルール", font=font(54, FONT_XB), fill=PINK, anchor="mm")
    for i, s in enumerate(["① 使う場所と時間を決める", "② 答えは丸写しせず、ヒントをもらう", "③ 困ったときはパパ・ママに相談する"]):
        d.text((x0 + 50, y0 + 112 + i * 72), s, font=font(40, FONT_B), fill=INK)
    speech(im, ["これなら", "守れそう！"], 870, 480, rina, max_len=80)
    speech(im, ["みんなで決めた", "約束だからね！"], 220, 480, papa, max_len=60)
    return im


def slide8():
    dy = 120
    im = load("8_egao", dy)
    papa, aina = (310, 380 + dy), (690, 370 + dy)
    speech(im, ["AIを使わせないことより、AIとの", "付き合い方を教えることが大切なんだね！"], 540, 105, aina, size=34, max_len=110)
    speech(im, ["親も一緒に", "学んでいかないとな！"], 310, 300, papa, size=38, max_len=60)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 1110, W - 40, 1325), 40, fill=(255, 252, 246, 240), outline=(240, 170, 150), width=6)
    d.text((W / 2, 1180), "禁止するより、一緒に考える。", font=font(64, FONT_XB), fill=PINK, anchor="mm",
           stroke_width=3, stroke_fill=(255, 255, 255))
    d.text((W / 2, 1268), "冬休み前に、親子でAIルールを決めてみてね！", font=font(38, FONT_B), fill=BLUE, anchor="mm")
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for i, fn in enumerate([slide1, slide2, slide3, slide4, slide5, slide6, slide7, slide8], 1):
        fn().convert("RGB").save(OUT / f"{i:02d}.jpg", quality=95)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
