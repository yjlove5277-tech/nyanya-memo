"""
냐냐memo 패턴(하트·리본·반짝이·도트) 생성 — 일러스트의 손그림 느낌을 따라 직접 그림.
출력: assets/pattern/*.png (투명 PNG) + assets/pattern/tile.png (테마 배경 타일)
"""
import math
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "assets", "pattern")

RED = (208, 30, 60, 255)        # #D01E3C 포인트
BOW = (248, 59, 79, 255)        # #F83B4F 일러스트 리본 색
PINK = (244, 160, 186, 255)     # 연분홍 라인
PINK_SOFT = (250, 197, 213, 255)
SS = 4  # supersample


def bez(p0, p1, p2, p3, n=60):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0]
        y = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1]
        pts.append((x, y))
    return pts


def stroke(d, pts, w, color, closed=False):
    seq = list(pts) + ([pts[0]] if closed else [])
    d.line(seq, fill=color, width=int(w), joint="curve")
    r = w / 2.0
    for p in ([seq[0]] if closed else [seq[0], seq[-1]]):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)


def heart_unit():
    raw = []
    for i in range(361):
        t = math.pi * i / 180.0
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        raw.append((x, y))
    xs = [p[0] for p in raw]
    ys = [p[1] for p in raw]
    w = max(xs) - min(xs)
    h = max(ys) - min(ys)
    cx = (max(xs) + min(xs)) / 2
    cy = (max(ys) + min(ys)) / 2
    k = max(w, h) / 2.0
    return [((p[0] - cx) / k, (p[1] - cy) / k) for p in raw]


HEART_UNIT = heart_unit()


def heart_path(cx, cy, s, rot=0.0):
    pts = []
    for ux, uy in HEART_UNIT:
        x, y = ux * s, uy * s
        if rot:
            xr = x * math.cos(rot) - y * math.sin(rot)
            yr = x * math.sin(rot) + y * math.cos(rot)
            x, y = xr, yr
        pts.append((cx + x, cy + y))
    return pts


def draw_heart(size=512, filled=False, rot=0.0, color=PINK):
    S = size * SS
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = heart_path(S / 2, S * 0.50, S * 0.42, rot)
    if filled:
        d.polygon(pts, fill=color)
    else:
        stroke(d, pts, S * 0.032, color, closed=True)
    return im.resize((size, size), Image.LANCZOS)


def draw_bow(size=512, color=BOW):
    """리본 — 두 고리 + 매듭 + 두 꼬리 (일러스트 리본 실루엣)"""
    S = size * SS
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy, k = S * 0.5, S * 0.44, 0.95
    S2 = S * k
    for sgn in (-1, 1):
        A = (cx + sgn * 0.030 * S2, cy - 0.085 * S2)
        B = (cx + sgn * 0.030 * S2, cy + 0.085 * S2)
        loop = [A]
        loop += bez(A, (cx + sgn * 0.20 * S2, cy - 0.33 * S2),
                    (cx + sgn * 0.47 * S2, cy - 0.28 * S2),
                    (cx + sgn * 0.45 * S2, cy - 0.01 * S2))
        loop += bez((cx + sgn * 0.45 * S2, cy - 0.01 * S2),
                    (cx + sgn * 0.44 * S2, cy + 0.24 * S2),
                    (cx + sgn * 0.18 * S2, cy + 0.30 * S2), B)
        d.polygon(loop, fill=color)
        baseL = (cx + sgn * 0.008 * S2, cy + 0.03 * S2)
        baseR = (cx + sgn * 0.080 * S2, cy + 0.045 * S2)
        tipIn = (cx + sgn * 0.088 * S2, cy + 0.395 * S2)
        notch = (cx + sgn * 0.112 * S2, cy + 0.325 * S2)
        tipOut = (cx + sgn * 0.152 * S2, cy + 0.385 * S2)
        d.polygon([baseL, tipIn, notch, tipOut, baseR], fill=color)
    d.rounded_rectangle([cx - 0.070 * S2, cy - 0.130 * S2,
                         cx + 0.070 * S2, cy + 0.130 * S2],
                        radius=0.060 * S2, fill=color)
    return im.resize((size, size), Image.LANCZOS)


def draw_sparkle(size=512, color=PINK):
    S = size * SS
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = S / 2
    r1, r2 = S * 0.42, S * 0.10
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i
        r = r1 if i % 2 == 0 else r2
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=color)
    return im.resize((size, size), Image.LANCZOS)


def draw_dot(size=64, color=PINK_SOFT):
    S = size * SS
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((0, 0, S - 1, S - 1), fill=color)
    return im.resize((size, size), Image.LANCZOS)


def make_tile(size=240):
    tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))

    def put(img, xy, alpha):
        a = img.copy()
        a.putalpha(a.split()[-1].point(lambda v: int(v * alpha)))
        tile.alpha_composite(a, xy)

    put(draw_heart(56), (8, 12), 0.85)
    put(draw_bow(74), (132, 4), 0.55)
    put(draw_heart(30, filled=True), (58, 108), 0.5)
    put(draw_sparkle(22), (104, 78), 0.75)
    put(draw_heart(44), (172, 118), 0.6)
    put(draw_bow(40), (18, 160), 0.4)
    put(draw_heart(34, filled=True), (122, 172), 0.35)
    put(draw_dot(12), (196, 78), 0.55)
    put(draw_dot(8), (86, 150), 0.45)
    put(draw_heart(26), (196, 194), 0.5)
    return tile


def main():
    os.makedirs(OUT, exist_ok=True)
    draw_heart(256).save(os.path.join(OUT, "heart.png"))
    draw_heart(160, filled=True, color=PINK).save(os.path.join(OUT, "heart_solid.png"))
    draw_heart(96, filled=True, color=RED).save(os.path.join(OUT, "heart_red.png"))
    draw_bow(320).save(os.path.join(OUT, "bow.png"))
    draw_sparkle(96).save(os.path.join(OUT, "sparkle.png"))
    tile = make_tile(240)
    tile.save(os.path.join(OUT, "tile.png"))
    print("patterns done")


if __name__ == "__main__":
    main()
