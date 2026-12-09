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
# 顔・頭の四角（keyframes の座標）。切り抜きで切らない・吹き出しをかけないための確認用
FACES = {"1_kitchen": [(40, 500, 300, 760), (480, 40, 800, 460)],
         "2_living": [(160, 450, 480, 720), (560, 60, 880, 560)],
         "3_papa": [(170, 470, 420, 740), (640, 180, 900, 500), (30, 440, 180, 560)],
         "4_shagamu": [(120, 450, 400, 760), (480, 360, 820, 700)],
         "5_tablet": [(100, 290, 520, 640), (540, 440, 880, 760)],
         "6_kazoku": [(120, 310, 370, 600), (470, 460, 700, 720), (400, 440, 490, 620), (690, 330, 960, 640)],
         "7_card": [(170, 370, 450, 680), (590, 450, 820, 700)],
         "8_egao": [(210, 270, 450, 560), (410, 390, 610, 620), (620, 240, 880, 560)]}
CHECK = []  # 吹き出しの外枠（出力座標）を集めて、顔とかさならないか確かめる


def crop(name, x0, y0, w):
    """keyframes の座標で (x0, y0) から幅 w の4:5を、元の大きい絵から切り抜いて 1080×1350 に。
    ぼかし・色の変更はしない（12/9 希さん）。絵の外に出るときはエラーにする。"""
    big = Image.open(KF / f"{name.split('_')[0]}_orig.png").convert("RGB")
    sw, sh = big.size
    s = sw / W
    oy = (sh / s - H) * OFS[name]
    box = (x0 * s, (y0 + oy) * s, (x0 + w) * s, (y0 + oy + w * 5 / 4) * s)
    assert box[0] >= -1 and box[1] >= -1 and box[2] <= sw + 1 and box[3] <= sh + 1, (name, box, sw, sh)
    return big.crop(tuple(round(v) for v in box)).resize((W, H), Image.LANCZOS).convert("RGBA")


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
    CHECK.append(("吹き出し", lines[0], cx - rx * 0.85, cy - ry * 0.85, cx + rx * 0.85, cy + ry * 0.85))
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
    CHECK.append(("心の声", lines[0], cx - rx, cy - ry, cx + rx, cy + ry))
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


CUR = {}


def scene(name, x0, y0, w):
    CUR.update(name=name, x0=x0, y0=y0, w=w)
    return crop(name, x0, y0, w), (lambda p: to_out(p, x0, y0, w))


def s01():
    im, _ = scene("1_kitchen", 0, 0, 1080)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 990, W - 50, 1310), 44, fill=(255, 252, 246, 240), outline=(240, 170, 150), width=6)
    CHECK.append(("タイトル", "", 50, 990, W - 50, 1310))
    y = 1012
    for txt, size, col in [("子どものAIルール", 56, BLUE), ("冬休みの宿題", 100, PINK), ("どこまでOK？", 76, BLUE)]:
        d.text((W / 2, y + size / 2), txt, font=font(size, FONT_XB), fill=col, anchor="mm",
               stroke_width=4, stroke_fill=(255, 255, 255))
        y += size + 18
    im.alpha_composite(small_logo(), (30, 30))
    return im


def s02():
    im, P = scene("2_living", 0, 0, 1080)
    rina, aina = P((360, 570)), P((650, 350))
    speech(im, ["お正月のこと", "調べる宿題、"], 270, 125, rina, size=52, max_len=0)
    speech(im, ["AIで", "やっていい？"], 270, 335, rina, size=52, max_len=60)
    speech(im, ["えっ？", "宿題にAI？"], 860, 1000, aina, size=54, max_len=80)
    return im


def s03():
    im, P = scene("2_living", 100, -25, 880)
    rina, aina = P((360, 570)), P((650, 350))
    speech(im, ["ゆいちゃんも", "使ってるって"], 280, 130, rina, size=52, max_len=0)
    speech(im, ["言ってたよ！"], 280, 300, rina, size=52, max_len=80)
    thought(im, ["便利なのはわかるけど、", "自分で考えなくならないかな…？"], 560, 1235, P((700, 420)), size=40)
    return im


def s04():
    im, P = scene("3_papa", 0, 0, 1080)
    papa, aina = P((290, 570)), P((750, 330))
    speech(im, ["宿題にAIはダメって", "言っとけば？"], 320, 125, papa, size=46, max_len=0)
    speech(im, ["でも、これからAIを", "使う時代だよ？"], 320, 345, aina, size=46, max_len=0)
    speech(im, ["禁止するだけじゃ、正しい使い方も", "覚えられないんじゃない？"], 540, 1200, aina, size=44, max_len=90)
    return im


def s05():
    im, P = scene("4_shagamu", 0, 0, 1080)
    rina, aina = P((330, 570)), P((590, 570))
    speech(im, ["ねえ、AIで宿題の", "何をしたいの？"], 420, 150, aina, size=52, max_len=80)
    speech(im, ["わからないことを", "教えてほしいだけだよ！"], 360, 1180, rina, size=50, max_len=110)
    return im


def s06():
    im, P = scene("4_shagamu", 40, 180, 860)
    rina, aina = P((330, 570)), P((590, 570))
    speech(im, ["そっか！じゃあ、答えを教えて", "もらうんじゃなくて、"], 540, 112, aina, size=46, max_len=0)
    speech(im, ["ヒントをもらうのはどう？"], 760, 1010, aina, size=46, max_len=0)
    speech(im, ["それなら自分でも", "考えられそう！"], 300, 1200, rina, size=52, max_len=90)
    return im


def s07():
    im, P = scene("5_tablet", 0, 0, 1080)
    aina = P((460, 500))
    speech(im, ["AIにこう", "お願いしてみよう！"], 270, 140, aina, size=52, max_len=60)
    d = ImageDraw.Draw(im)
    cx0, cy0, cx1, cy1 = 560, 40, 1060, 250
    CHECK.append(("カード", "", cx0, cy0, cx1, cy1))
    d.rounded_rectangle((cx0 + 6, cy0 + 8, cx1 + 6, cy1 + 8), 24, fill=(90, 70, 60, 60))
    d.rounded_rectangle((cx0, cy0, cx1, cy1), 24, fill=(255, 255, 255, 250), outline=LINE, width=4)
    d.text((cx0 + 24, cy0 + 16), "AIへのお願い", font=font(30, FONT_XB), fill=(110, 110, 130))
    for i, t in enumerate(["答えは教えないで、", "ヒントを1つずつ出して"]):
        d.text((cx0 + 24, cy0 + 66 + i * 66), t, font=font(44, FONT_XB), fill=INK)
    return im


def s08():
    im, P = scene("5_tablet", 50, 200, 900)
    tab, rina = P((550, 1150)), P((660, 550))
    speech(im, ["お正月って聞くと、どんなことを", "思い浮かべるかな？"], 560, 860, tab, size=44, fill=(214, 236, 252, 252),
           max_len=70)
    speech(im, ["あっ！おせち料理！", "なんで食べるんだろう？"], 760, 1245, rina, size=44, max_len=0)
    return im


def s09():
    im, P = scene("6_kazoku", 0, 0, 1080)
    papa, aina = P((280, 540)), P((800, 560))
    speech(im, ["これならAIを使っても、", "自分で考えられそうだね！"], 600, 125, aina, size=50, max_len=60)
    speech(im, ["じゃあ、安心して使えるルールを", "みんなで決めようか！"], 540, 1180, papa, size=46, max_len=90)
    return im


def s10():
    im, P = scene("6_kazoku", 380, 230, 700)
    rina, aina = P((500, 580)), P((800, 560))
    speech(im, ["答えを", "そのまま書かない！"], 330, 970, rina, size=52, max_len=60)
    speech(im, ["いいね！", "ほかには？"], 820, 1200, aina, size=54, max_len=60)
    return im


def s11():
    im, P = scene("7_card", 0, 0, 1080)
    papa, rina = P((340, 520)), P((740, 580))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 40, 20, W - 40, 350
    CHECK.append(("ルールの紙", "", x0, y0, x1, y1))
    d.rounded_rectangle((x0 + 6, y0 + 8, x1 + 6, y1 + 8), 30, fill=(120, 80, 80, 60))
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=(255, 238, 243, 250), outline=(236, 140, 160), width=6)
    d.text((W / 2, y0 + 56), "わが家のAIルール", font=font(56, FONT_XB), fill=PINK, anchor="mm")
    for i, t in enumerate(["① 使う場所と時間を決める", "② 答えは丸写しせず、ヒントをもらう", "③ 困ったときはパパ・ママに相談する"]):
        d.text((x0 + 44, y0 + 112 + i * 72), t, font=font(44, FONT_B), fill=INK)
    speech(im, ["これなら", "守れそう！"], 820, 1000, rina, size=54, max_len=80)
    speech(im, ["みんなで決めた", "約束だからね！"], 300, 1200, papa, size=54, max_len=80)
    return im


def s12():
    im, P = scene("8_egao", 0, 0, 1080)
    papa, aina = P((310, 380)), P((690, 370))
    speech(im, ["AIを使わせないことより、AIとの", "付き合い方を教えることが大切なんだね！"], 540, 118, aina, size=40, max_len=40)
    speech(im, ["親も一緒に", "学んでいかないとな！"], 300, 860, papa, size=50, max_len=90)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 1110, W - 30, 1330), 40, fill=(255, 252, 246, 242), outline=(240, 170, 150), width=6)
    CHECK.append(("まとめの帯", "", 30, 1110, W - 30, 1330))
    d.text((W / 2, 1180), "禁止するより、一緒に考える。", font=font(70, FONT_XB), fill=PINK, anchor="mm",
           stroke_width=3, stroke_fill=(255, 255, 255))
    d.text((W / 2, 1272), "冬休み前に、親子でAIルールを決めてみてね！", font=font(42, FONT_B), fill=BLUE, anchor="mm")
    return im


def check(i):
    """顔が切れていないか、吹き出しが顔にかかっていないかを確かめて、ひとことで返す。"""
    n, x0, y0, w = CUR["name"], CUR["x0"], CUR["y0"], CUR["w"]
    k = W / w
    msg = []
    for fx0, fy0, fx1, fy1 in FACES[n]:
        ox0, oy0, ox1, oy1 = (fx0 - x0) * k, (fy0 - y0) * k, (fx1 - x0) * k, (fy1 - y0) * k
        if ox1 < 0 or ox0 > W or oy1 < 0 or oy0 > H:
            continue  # 画面の外（映っていない）
        if ox0 < -5 or ox1 > W + 5 or oy0 < -5 or oy1 > H + 5:
            msg.append("顔が切れている")
        for kind, t, bx0, by0, bx1, by1 in CHECK:
            if bx0 < ox1 and bx1 > ox0 and by0 < oy1 and by1 > oy0:
                msg.append(f"{kind}「{t}」が顔にかかる")
    for kind, t, bx0, by0, bx1, by1 in CHECK:
        if bx0 < -5 or bx1 > W + 5 or by0 < -5 or by1 > H + 5:
            msg.append(f"{kind}「{t}」がはみ出す")
    return msg


SLIDES = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for p in OUT.glob("*.jpg"):
        p.unlink()
    for i, fn in enumerate(SLIDES, 1):
        CHECK.clear()
        fn().convert("RGB").save(OUT / f"{i:02d}.jpg", quality=95)
        print(i, "OK" if not check(i) else check(i))
    print("wrote", OUT, len(SLIDES))


if __name__ == "__main__":
    main()
