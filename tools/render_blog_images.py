"""
블로그 공유용 이미지 2장 생성
  blog_thumb_nyanya_memo.png   1000×1000  썸네일
  blog_guide_nyanya_memo.png   1200×900   설치·실행 가이드
배경은 파스텔 핑크/화이트만 사용하고, 글자가 배경에 비치거나 잘리지 않도록 여백을 계산한다.

실행: QT_QPA_PLATFORM=offscreen python3 tools/render_blog_images.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("APPDATA", os.path.join(ROOT, ".preview_appdata"))
os.makedirs(os.environ["APPDATA"], exist_ok=True)

from datetime import date  # noqa: E402

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QPixmap  # noqa: E402

import main as app_main  # noqa: E402

FONT_PATH = "/workspace/assets/fonts/NotoSansKR-VF.ttf"
OUT = ROOT

INK = (58, 36, 36)
RED = (208, 30, 60)
MUTED = (150, 112, 124)
PINK_DEEP = (196, 106, 128)


def font(size, weight="Regular"):
    f = ImageFont.truetype(FONT_PATH, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:  # noqa: BLE001
        pass
    return f


def text_fit(draw, text, max_w, size, weight="Bold", min_size=12):
    """폭에 맞을 때까지 글자 크기를 줄인다 (글자 잘림 방지)"""
    s = size
    while s > min_size and draw.textlength(text, font=font(s, weight)) > max_w:
        s -= 1
    return font(s, weight)


def draw_text_center(draw, box, text, f, fill):
    b = draw.textbbox((0, 0), text, font=f)
    x = box[0] + (box[2] - box[0] - (b[2] - b[0])) / 2 - b[0]
    y = box[1] + (box[3] - box[1] - (b[3] - b[1])) / 2 - b[1]
    draw.text((x, y), text, font=f, fill=fill)


# --------------------------------------------------------------------------
# 앱 화면 캡처
# --------------------------------------------------------------------------
MEMO_TEXT = """11월 27일 금요일

· 겨울 다이어리 스티커 정리
· 12월 일정표 초안 만들기
· 텀블러 신상 재고 확인
· 저녁 7시 표지 시안 정리

오늘도 포근하게, 하나씩 :)"""

TODOS = [
    ("겨울 다이어리 스티커 정리", True),
    ("12월 일정표 초안 만들기", True),
    ("텀블러 신상 재고 확인", True),
    ("다이어리 표지 시안 3쪽 추가", False),
    ("12월 일정 캘린더에 옮기기", False),
]

CAL_NOTES = {
    "2026-11-03": "겨울 다이어리 표지 1차 시안",
    "2026-11-07": "주말 · 스티커 낱장 정리",
    "2026-11-12": "12월 일정표 초안",
    "2026-11-18": "텀블러 재고 확인",
    "2026-11-24": "다이어리 표지 색감 점검",
    "2026-11-27": "겨울 다이어리 스티커 마무리",
    "2026-11-30": "12월 다이어리 표지 마감",
}


def base_state(theme="blush", tab="memo", text=MEMO_TEXT):
    return {
        "id": "blog-" + tab,
        "title": "냐냐memo",
        "geometry": None,
        "opacity": 100,
        "always_on_top": True,
        "rolled": False,
        "theme": theme,
        "tab": tab,
        "memo": {"text": text, "font_size": 12},
        "todos": [{"id": f"t{i}", "text": t, "done": d} for i, (t, d) in enumerate(TODOS)],
        "ddays": [
            {"id": "d1", "label": "12월 다이어리 표지 마감", "date": "2026-11-30",
             "alarm": "17:00", "notified": ""},
            {"id": "d2", "label": "크리스마스", "date": "2026-12-25", "alarm": "", "notified": ""},
        ],
        "calendar_notes": dict(CAL_NOTES),
        "cal_month": "2026-11",
        "cal_date": "2026-11-27",
    }


TMPDATA = os.path.join(os.environ["APPDATA"], "NyanyaMemo")
os.makedirs(TMPDATA, exist_ok=True)
with open(os.path.join(TMPDATA, "data.json"), "w", encoding="utf-8") as f:
    json.dump({"version": 1, "notes": [base_state()]}, f, ensure_ascii=False)

app = app_main.App(["blog"])
ctrl = app.notes[0]


def shot(tab, theme="blush", size=(404, 566), dpr=2, text=MEMO_TEXT):
    w = ctrl
    w.state["theme"] = theme
    w._apply_theme(save=False)
    w.memo.setPlainText(text)
    w.state["memo"]["text"] = text
    w.state["todos"] = base_state()["todos"]
    w._rebuild_todos()
    w.state["calendar_notes"] = dict(CAL_NOTES)
    w.calendar._notes = w.state["calendar_notes"]
    w.calendar.refresh_month()
    w.calendar.select_date(date(2026, 11, 27), notify=False)
    w.resize(*size)
    idx = {"memo": 0, "todo": 1, "cal": 2, "dday": 3}[tab]
    w.tab_buttons[idx].setChecked(True)
    w.stack.setCurrentIndex(idx)
    w.show()
    app.qapp.processEvents()
    app.qapp.processEvents()
    pm = QPixmap(w.size() * dpr)
    pm.setDevicePixelRatio(dpr)
    pm.fill(Qt.transparent)
    w.render(pm)
    cache = os.path.join(ROOT, ".preview_cache")
    os.makedirs(cache, exist_ok=True)
    p = os.path.join(cache, f"_blog_{tab}.png")
    pm.save(p)
    return Image.open(p).convert("RGBA").resize((w.width(), w.height()), Image.LANCZOS)


# --------------------------------------------------------------------------
# 배경 · 장식
# --------------------------------------------------------------------------
def pastel_bg(W, H, top="FFF8FB", bottom="FFD3E2", alpha=0.06, scale=0.7):
    base = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(base)
    c1 = tuple(int(top[i:i + 2], 16) for i in (0, 2, 4))
    c2 = tuple(int(bottom[i:i + 2], 16) for i in (0, 2, 4))
    for y in range(H):
        t = (y / H) ** 1.08
        d.line([(0, y), (W, y)], fill=tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3)))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-W * 0.35, -H * 0.45, W * 0.55, H * 0.45], fill=(255, 255, 255, 225))
    gd.ellipse([W * 0.55, H * 0.55, W * 1.35, H * 1.35], fill=(255, 236, 244, 170))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    base = Image.alpha_composite(base.convert("RGBA"), glow)

    tile = Image.open(os.path.join(ROOT, "assets", "pattern", "tile.png")).convert("RGBA")
    tile = tile.resize((int(tile.width * scale), int(tile.height * scale)), Image.LANCZOS)
    tile.putalpha(tile.split()[3].point(lambda v: int(v * alpha)))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for y in range(-tile.height, H + tile.height, tile.height):
        for x in range(-tile.width, W + tile.width, tile.width):
            layer.alpha_composite(tile, (x, y))
    return Image.alpha_composite(base, layer)


def soft_shadow(size, radius=26, blur=26, alpha=95, offset=(0, 14)):
    w, h = size
    pad = blur * 3
    sh = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.rounded_rectangle([pad, pad, pad + w, pad + h], radius=radius, fill=(146, 74, 92, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    return sh, (offset[0] - pad, offset[1] - pad)


def paste_shadowed(base, img, pos, radius=30, blur=30, alpha=100, offset=(0, 18), scale=1.0):
    if scale != 1.0:
        img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    sh, off = soft_shadow(img.size, radius=radius * scale, blur=blur, alpha=alpha, offset=offset)
    base.alpha_composite(sh, (pos[0] + off[0], pos[1] + off[1]))
    base.alpha_composite(img, pos)
    return base


def chip(draw, xy, text, f, fg=RED, bg=(255, 255, 255, 240), border=(243, 205, 218), pad=(16, 8)):
    b = draw.textbbox((0, 0), text, font=f)
    w, h = b[2] - b[0], b[3] - b[1]
    x, y = xy
    draw.rounded_rectangle([x, y, x + w + pad[0] * 2, y + h + pad[1] * 2],
                           radius=(h + pad[1] * 2) // 2 + 1, fill=bg, outline=border, width=2)
    draw.text((x + pad[0] - b[0], y + pad[1] - b[1]), text, font=f, fill=fg)
    return x + w + pad[0] * 2


# --------------------------------------------------------------------------
# 1. 썸네일 1000×1000
# --------------------------------------------------------------------------
def thumb():
    W = H = 1000
    bg = pastel_bg(W, H, alpha=0.05, scale=0.62).convert("RGBA")
    d = ImageDraw.Draw(bg)

    # 상단 배지
    bf = font(19, "Bold")
    label = "WINDOWS DESKTOP WIDGET"
    bw = d.textlength(label, font=bf)
    d.rounded_rectangle([72, 66, 72 + bw + 44, 66 + 44], radius=22, fill=(255, 255, 255, 238),
                        outline=(244, 202, 216), width=2)
    d.text((94, 76), label, font=bf, fill=(214, 96, 124))

    # 타이틀
    ft = font(86, "Bold")
    d.text((70, 126), "냐냐memo", font=ft, fill=INK)
    fs = font(30, "Bold")
    d.text((72, 236), "키티 올인원 메모지", font=fs, fill=(150, 88, 106))
    fd = font(21)
    d.text((72, 286), "메모 · 할 일 · 캘린더 · 디데이, 한 화면에", font=fd, fill=MUTED)

    # 위젯 (메모 모드)
    sc = 0.92
    img = shot("memo")
    img = img.resize((int(404 * sc), int(566 * sc)), Image.LANCZOS)
    tile_card = Image.new("RGBA", (img.width + 8, img.height + 8), (0, 0, 0, 0))
    tile_card.alpha_composite(img, (4, 4))
    paste_shadowed(bg, tile_card, (72, 356), radius=32, blur=26, alpha=120, offset=(0, 16))

    # 캐릭터
    kitty = Image.open(os.path.join(ROOT, "assets", "kitty_tumbler.png")).convert("RGBA")
    kw = 286
    kh = int(kitty.height * kw / kitty.width)
    kitty = kitty.resize((kw, kh), Image.LANCZOS)
    sh, off = soft_shadow(kitty.size, radius=10, blur=22, alpha=70, offset=(0, 12))
    bg.alpha_composite(sh, (1000 - kw - 40 + off[0], 668 + off[1]))
    bg.alpha_composite(kitty, (1000 - kw - 40, 668))

    # 오른쪽 위 작은 배지
    fsmall = font(17, "Bold")
    for i, t in enumerate(("무료", "설치 없이 실행")):
        tw = d.textlength(t, font=fsmall)
        bx = 1000 - 72 - (tw + 34)
        by = 66 + i * 56
        d.rounded_rectangle([bx, by, bx + tw + 34, by + 40], radius=20,
                            fill=(255, 255, 255, 232), outline=(244, 202, 216), width=2)
        d.text((bx + 17, by + 9), t, font=fsmall, fill=(206, 90, 116))

    # 하단 칩
    fchip = font(19, "Bold")
    x = 72
    for t in ("메모", "할 일", "캘린더", "디데이"):
        x = chip(d, (x, 916), t, fchip, fg=(255, 255, 255), bg=(208, 30, 60, 242),
                 border=(208, 30, 60, 242)) + 10

    bg.convert("RGB").save(os.path.join(OUT, "blog_thumb_nyanya_memo.png"))
    print("saved blog_thumb_nyanya_memo.png")


# --------------------------------------------------------------------------
# 2. 실행 가이드 1200×900
# --------------------------------------------------------------------------
def wrap(draw, text, fnt, max_w):
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def guide():
    W, H = 1200, 900
    bg = pastel_bg(W, H, alpha=0.04, scale=0.66).convert("RGBA")
    d = ImageDraw.Draw(bg)

    d.text((64, 54), "INSTALL   GUIDE", font=font(18, "Bold"), fill=(214, 96, 124))
    d.text((62, 84), "냐냐memo 설치하고 바로 쓰기", font=font(46, "Bold"), fill=INK)
    d.text((64, 158), "윈도우 10 / 11  ·  설치 없이 실행하는 단일 파일", font=font(20), fill=MUTED)

    steps = [
        ("1", "내려받기",
         "GitHub Releases 에서 NyanyaMemo-windows-x64.exe 파일을 내려받아요."),
        ("2", "실행",
         "받은 .exe 더블클릭. ‘Windows의 PC 보호’ 창이 뜨면 추가 정보 → 실행을 눌러 주세요."),
        ("3", "바탕화면에 두고 쓰기",
         "헤더를 잡고 드래그해 위치를 옮기고, 핀으로 항상 위에 고정해요. 투명도는 60~100%."),
    ]
    shots = [shot("todo"), shot("cal"), shot("memo")]

    col_x = [64, 438, 812]
    col_w = 310
    top, bot = 226, 800
    sc = 0.60
    for px, (num, title, desc), sh_img in zip(col_x, steps, shots):
        d.rounded_rectangle([px, top, px + col_w, bot], radius=26, fill=(255, 255, 255, 240),
                            outline=(246, 210, 222), width=2)
        d.ellipse([px + 20, top + 20, px + 56, top + 56], fill=RED)
        draw_text_center(d, (px + 20, top + 20, px + 56, top + 56), num, font(20, "Bold"),
                         (255, 255, 255))
        ft = text_fit(d, title, col_w - 92, 21, "Bold")
        d.text((px + 68, top + 26), title, font=ft, fill=INK)

        fdesc = font(15)
        ly = top + 74
        for ln in wrap(d, desc, fdesc, col_w - 44):
            d.text((px + 22, ly), ln, font=fdesc, fill=(126, 90, 100))
            ly += 23

        im = sh_img.resize((int(404 * sc), int(566 * sc)), Image.LANCZOS)
        ix = px + (col_w - im.width) // 2
        paste_shadowed(bg, im, (ix, bot - im.height - 16), radius=24, blur=20, alpha=80,
                       offset=(0, 12))

    d.rounded_rectangle([64, 822, 1136, 872], radius=20, fill=(255, 255, 255, 234),
                        outline=(246, 212, 223), width=2)
    d.text((86, 836), "입력한 내용은 자동 저장돼요  ·  %APPDATA%\\NyanyaMemo\\data.json",
           font=font(16, "Bold"), fill=(170, 92, 112))

    bg.convert("RGB").save(os.path.join(OUT, "blog_guide_nyanya_memo.png"))
    print("saved blog_guide_nyanya_memo.png")


thumb()
guide()
print("blog images done")
