"""カルーセル「冬休みの宿題どこまでOK？」8枚（4:5・1080×1350）を仕上げる。

絵は Kling Image 4.0 で作り（文字なし）、3:4 から 4:5 に切ったもの（output/fuyu_carousel/keyframes/）。
吹き出し・タイトル・タブレットのチャット・ルールのカードを、ここで乗せる。
台本はコンサルの方の原文のまま（言いかえ・削りなし）。吹き出しは2行まで。長いセリフは吹き出しを分ける。
"""
from pathlib import Path

from PIL import Image, ImageDraw

from render import FONT_B, FONT_XB, INK, font
from short_ai_ok import small_logo

ROOT = Path(__file__).resolve().parents[1]
KF = ROOT / "output" / "fuyu_carousel" / "keyframes"
OUT = ROOT / "output" / "fuyu_carousel" / "slides"
W, H = 1080, 1350

COL = {"娘": (236, 110, 140), "ママ": (150, 120, 200), "パパ": (90, 130, 175), "心": (150, 120, 200)}
TAG = {"娘": "娘", "ママ": "ママ", "パパ": "パパ", "心": "ママの心の声"}
BLUE, PINK = (90, 110, 170), (236, 92, 108)


def bubble(base, who, lines, x, y, tail=None, size=40, align="left"):
    """吹き出し。x は左はし（align="right" なら右はし）、y は上はし。tail=(tx,ty) はしっぽの先。"""
    fnt = font(size, FONT_B)
    lh = int(size * 1.38)
    tw = max(int(fnt.getlength(s)) for s in lines)
    bw, bh = tw + 56, lh * len(lines) + 40
    if align == "right":
        x = x - bw
    col = COL[who]
    d = ImageDraw.Draw(base)
    if tail:  # しっぽは短く（最大70px）。顔にかからないように、向きだけ人物に向ける
        cx = min(max(tail[0], x + 50), x + bw - 50)
        cy = y + bh if tail[1] > y + bh else y
        dx, dy = tail[0] - cx, tail[1] - cy
        n = max(1.0, (dx * dx + dy * dy) ** 0.5)
        k = min(1.0, 70 / n)
        tail = (cx + dx * k, cy + dy * k)
    if tail:
        cx = min(max(tail[0], x + 50), x + bw - 50)
        cy = y + bh if tail[1] > y + bh else y
        d.polygon([(cx - 22, cy), (cx + 22, cy), tail], fill=(255, 255, 255, 245), outline=col)
        d.line([(cx - 22, cy), tail, (cx + 22, cy)], fill=col, width=5)
    box = (x, y, x + bw, y + bh)
    if who == "心":  # 心の声は点線のふち
        d.rounded_rectangle(box, 40, fill=(255, 255, 255, 240))
        for i in range(0, bw, 26):
            d.line([(x + i, y), (x + min(i + 14, bw), y)], fill=col, width=5)
            d.line([(x + i, y + bh), (x + min(i + 14, bw), y + bh)], fill=col, width=5)
        for i in range(0, bh, 26):
            d.line([(x, y + i), (x, y + min(i + 14, bh))], fill=col, width=5)
            d.line([(x + bw, y + i), (x + bw, y + min(i + 14, bh))], fill=col, width=5)
    else:
        d.rounded_rectangle(box, 34, fill=(255, 255, 255, 245), outline=col, width=5)
    if tail:  # しっぽの根もとのふちを消す
        cx = min(max(tail[0], x + 50), x + bw - 50)
        cy = y + bh if tail[1] > y + bh else y
        d.line([(cx - 17, cy), (cx + 17, cy)], fill=(255, 255, 255, 245), width=7)
    tf = font(24, FONT_XB)
    tag = TAG[who]
    tgw = int(tf.getlength(tag)) + 28
    d.rounded_rectangle((x + 18, y - 18, x + 18 + tgw, y + 16), 17, fill=col)
    d.text((x + 18 + tgw / 2, y - 1), tag, font=tf, fill=(255, 255, 255), anchor="mm")
    for i, s in enumerate(lines):
        d.text((x + 28, y + 22 + i * lh), s, font=fnt, fill=INK)
    return bw, bh


def load(name):
    return Image.open(KF / f"{name}.png").convert("RGBA").resize((W, H))


def slide1():
    im = load("1_kitchen")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 1010, W - 50, 1310), 44, fill=(255, 252, 246, 238), outline=(240, 170, 150), width=6)
    y = 1035
    for txt, size, col in [("子どものAIルール", 50, BLUE), ("冬休みの宿題", 92, PINK), ("どこまでOK？", 70, BLUE)]:
        f = font(size, FONT_XB)
        d.text((W / 2, y + size / 2), txt, font=f, fill=col, anchor="mm", stroke_width=4, stroke_fill=(255, 255, 255))
        y += size + 22
    im.alpha_composite(small_logo(), (30, 30))
    return im


def slide2():
    im = load("2_living")
    bubble(im, "娘", ["お正月のこと調べる宿題、", "AIでやっていい？"], 40, 60, tail=(300, 450))
    bubble(im, "ママ", ["えっ？宿題にAI？"], W - 40, 470, tail=(720, 430), align="right")
    bubble(im, "娘", ["ゆいちゃんも使ってるって", "言ってたよ！"], 40, 960, tail=(300, 850))
    bubble(im, "心", ["便利なのはわかるけど、", "自分で考えなくならないかな…？"], W - 40, 1160, align="right")
    return im


def slide3():
    im = load("3_papa")
    bubble(im, "パパ", ["宿題にAIはダメって", "言っとけば？"], 40, 60, tail=(330, 470))
    bubble(im, "ママ", ["でも、これからAIを", "使う時代だよ？"], W - 40, 960, tail=(850, 900), align="right")
    bubble(im, "ママ", ["禁止するだけじゃ、正しい使い方も", "覚えられないんじゃない？"], W - 40, 1165, align="right")
    return im


def slide4():
    im = load("4_shagamu")
    bubble(im, "ママ", ["ねえ、AIで宿題の何をしたいの？"], W - 40, 50, tail=(760, 440), align="right")
    bubble(im, "娘", ["わからないことを", "教えてほしいだけだよ！"], 40, 210, tail=(300, 460))
    bubble(im, "ママ", ["そっか！じゃあ、答えを教えて", "もらうんじゃなくて、"], W - 40, 930, tail=(800, 760), align="right")
    bubble(im, "ママ", ["ヒントをもらうのはどう？"], W - 40, 1100, align="right")
    bubble(im, "娘", ["それなら自分でも", "考えられそう！"], 40, 1170, tail=(280, 1080))
    return im


def slide5():
    im = load("5_tablet")
    bubble(im, "ママ", ["AIにこうお願いしてみよう！"], 40, 50, tail=(380, 330))
    d = ImageDraw.Draw(im)
    px0, py0, px1, py1 = 30, 690, W - 30, 1330
    d.rounded_rectangle((px0 + 6, py0 + 8, px1 + 6, py1 + 8), 40, fill=(90, 70, 60, 70))
    d.rounded_rectangle((px0, py0, px1, py1), 40, fill=(250, 250, 252, 250), outline=(200, 200, 210), width=4)
    # AIへのお願い
    hf = font(26, FONT_XB)
    d.rounded_rectangle((px0 + 30, py0 + 26, px0 + 210, py0 + 66), 20, fill=(120, 120, 140))
    d.text((px0 + 120, py0 + 46), "AIへのお願い", font=hf, fill=(255, 255, 255), anchor="mm")
    req = ["小学生の娘がお正月について調べています。", "答えは直接教えず、自分で考えられるように",
           "ヒントや質問を1つずつ出してください。", "小学生の女の子に話しかけるように、やさしい言葉でお願いします。"]
    rf = font(29, FONT_B)
    ry = py0 + 84
    d.rounded_rectangle((px0 + 30, ry - 10, px1 - 30, ry + 4 * 42 + 6), 22, fill=(236, 236, 242))
    for i, s in enumerate(req):
        d.text((px0 + 46, ry + i * 42), s, font=rf, fill=INK)
    # AI（左・青）
    af = font(36, FONT_B)
    ay = ry + 4 * 42 + 34
    ai = ["お正月って聞くと、", "どんなことを思い浮かべるかな？"]
    aw = max(int(af.getlength(s)) for s in ai) + 52
    d.ellipse((px0 + 30, ay, px0 + 90, ay + 60), fill=(80, 140, 220))
    d.text((px0 + 60, ay + 30), "AI", font=font(26, FONT_XB), fill=(255, 255, 255), anchor="mm")
    d.rounded_rectangle((px0 + 104, ay, px0 + 104 + aw, ay + 2 * 50 + 30), 28, fill=(214, 232, 252))
    for i, s in enumerate(ai):
        d.text((px0 + 130, ay + 16 + i * 50), s, font=af, fill=INK)
    # 娘（右・ピンク）
    gy = ay + 2 * 50 + 50
    gl = ["あっ！おせち料理！", "なんで食べるんだろう？"]
    gw = max(int(af.getlength(s)) for s in gl) + 52
    d.rounded_rectangle((px1 - 30 - gw, gy, px1 - 30, gy + 2 * 50 + 30), 28, fill=(253, 220, 230))
    for i, s in enumerate(gl):
        d.text((px1 - 30 - gw + 26, gy + 16 + i * 50), s, font=af, fill=INK)
    return im


def slide6():
    im = load("6_kazoku")
    bubble(im, "ママ", ["これならAIを使っても、", "自分で考えられそうだね！"], W - 40, 40, tail=(860, 400), align="right")
    bubble(im, "パパ", ["じゃあ、安心して使えるルールを", "みんなで決めようか！"], 40, 215, tail=(260, 400))
    bubble(im, "娘", ["答えをそのまま書かない！"], 40, 1010, tail=(520, 720))
    bubble(im, "ママ", ["いいね！ほかには？"], W - 40, 1190, align="right")
    return im


def slide7():
    im = load("7_card")
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 60, 40, W - 60, 380
    d.rounded_rectangle((x0 + 6, y0 + 8, x1 + 6, y1 + 8), 30, fill=(120, 80, 80, 60))
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=(255, 238, 243, 248), outline=(236, 140, 160), width=6)
    d.text((W / 2, y0 + 56), "わが家のAIルール", font=font(54, FONT_XB), fill=PINK, anchor="mm")
    rf = font(40, FONT_B)
    for i, s in enumerate(["① 使う場所と時間を決める", "② 答えは丸写しせず、ヒントをもらう", "③ 困ったときはパパ・ママに相談する"]):
        d.text((x0 + 50, y0 + 112 + i * 72), s, font=rf, fill=INK)
    bubble(im, "娘", ["これなら守れそう！"], W - 40, 1010, tail=(780, 700), align="right")
    bubble(im, "パパ", ["みんなで決めた約束だからね！"], 40, 1190, tail=(380, 1060))
    return im


def slide8():
    im = load("8_egao")
    bubble(im, "ママ", ["AIを使わせないことより、", "AIとの付き合い方を教えることが大切なんだね！"], W - 40, 30,
           tail=(880, 300), align="right", size=36)
    bubble(im, "パパ", ["親も一緒に学んでいかないとな！"], 40, 900, tail=(330, 700), size=36)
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
