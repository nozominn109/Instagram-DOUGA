"""カルーセル「冬休みの宿題どこまでOK？」12枚：吹き出し・文字・ロゴなしの絵だけを書き出す。

12/9 希さん「A」（計画側から）：絵（文字なし）＝制作の会話、吹き出し・セリフ・タイトル文字＝ウィル（Muse）。
ぼかしなし・元の色のまま・窓の外もそのまま。4:5（1080×1350）。頭・顔を切らない。
4枚目は、哲（座る）とママ（立つ）の2人とも大きく。
切り抜きは fuyu_carousel12.py（12枚版）と同じ（4枚目だけ2人に寄せた）。
"""
from pathlib import Path

from fuyu_carousel12 import FACES, H, W, crop

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "投稿ライブラリ" / "田中家_Instagram" / "未定_カルーセル_冬休みの宿題どこまでOK" / "絵_文字なし"

CROPS = [
    ("1_kitchen", 0, 0, 1080),    # 1 タイトル：キッチンでプリントを持って話しかける莉奈
    ("2_living", 0, 0, 1080),     # 2 タブレットの莉奈と、おどろくママ
    ("2_living", 100, -25, 880),  # 3 考えこむママに寄せる（莉奈も入る）
    ("3_papa", 0, 120, 920),    # 4 ソファの哲と立つママ（2人に寄せた）
    ("4_shagamu", 0, 0, 1080),    # 5 しゃがむママと莉奈
    ("4_shagamu", 20, 150, 900),  # 6 2人に寄せる
    ("5_tablet", 0, 0, 1080),     # 7 並んでテーブルのタブレット
    ("5_tablet", 50, 140, 900),   # 8 タブレットに寄せる
    ("6_kazoku", 0, 0, 1080),     # 9 家族3人
    ("6_kazoku", 380, 230, 700),  # 10 手をあげる莉奈とママに寄せる
    ("7_card", 0, 0, 1080),       # 11 タブレットにカードを貼る莉奈と哲
    ("8_egao", 0, 0, 1080),       # 12 家族3人の笑顔
]


def faces_ok(name, x0, y0, w):
    k = W / w
    bad = []
    for fx0, fy0, fx1, fy1 in FACES[name]:
        ox0, oy0, ox1, oy1 = (fx0 - x0) * k, (fy0 - y0) * k, (fx1 - x0) * k, (fy1 - y0) * k
        if ox1 < 0 or ox0 > W or oy1 < 0 or oy0 > H:
            continue
        if ox0 < -5 or ox1 > W + 5 or oy0 < -5 or oy1 > H + 5:
            bad.append((round(ox0), round(oy0), round(ox1), round(oy1)))
    return bad


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for i, (n, x0, y0, w) in enumerate(CROPS, 1):
        crop(n, x0, y0, w).convert("RGB").save(OUT / f"{i:02d}.jpg", quality=95)
        print(i, n, "顔OK" if not faces_ok(n, x0, y0, w) else faces_ok(n, x0, y0, w))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
