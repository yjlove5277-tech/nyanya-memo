"""
키티(텀블러를 든) 일러스트 누끼 추출
입력: tools/source/kitty_tumbler.png  (흰 배경 일러스트 원본)
출력:
  assets/kitty_tumbler.png      투명 PNG 전신 (2배 업스케일)
  assets/kitty_icon_256.png     헤더·트레이·토스트용 아이콘 256
  assets/kitty_icon.png         아이콘 512
  assets/app_icon.ico           Windows ICO (16~256)
"""
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, "assets")
SRC = os.path.join(HERE, "source", "kitty_tumbler.png")

BG_THRESHOLD = 236   # 흰 배경(약 250) 판정: 최소 채널이 이 값 이상이면 배경 후보
SCALE = 1


def silhouette(path):
    """테두리에서 시작하는 플러드필로 '배경'만 지운다.
    키티 얼굴처럼 캐릭터 안쪽의 흰색은 윤곽선에 막혀 지워지지 않는다."""
    rgba = Image.open(path).convert("RGBA")
    rgb = np.asarray(rgba.convert("RGB")).astype(np.float32)
    h, w = rgb.shape[:2]

    cand = (rgb.min(axis=2) >= BG_THRESHOLD).astype(np.uint8)
    # 배경 후보 중 테두리와 연결된 것만 배경으로 인정
    n, lbl = cv2.connectedComponents(cand, 8)
    border_ids = set(lbl[0, :].tolist()) | set(lbl[-1, :].tolist())
    border_ids |= set(lbl[:, 0].tolist()) | set(lbl[:, -1].tolist())
    border_ids.discard(0)
    bg = np.isin(lbl, list(border_ids)).astype(np.uint8)

    fg = (1 - bg).astype(np.uint8)
    # 작은 먼지 제거
    n, lbl, stats, _ = cv2.connectedComponentsWithStats(fg, 8)
    keep = np.zeros_like(fg)
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] >= 60:
            keep[lbl == i] = 1
    fg = keep
    # 윤곽선 안쪽의 우연한 흰 구멍(1px) 막기
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    return rgb, fg, w, h


def build_alpha(fg, scale=SCALE):
    """이진 마스크 → 부드러운 알파 (경계 계단 최소화)"""
    b = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 0.9)
    a = np.clip((b - 0.35) / 0.35, 0.0, 1.0)
    a = a * a * (3.0 - 2.0 * a)  # smoothstep
    h, w = a.shape
    a = cv2.resize(a, (w * scale, h * scale), interpolation=cv2.INTER_LANCZOS4)
    return np.clip(a, 0, 1)


def main():
    rgb, fg, w, h = silhouette(SRC)
    os.makedirs(ASSETS, exist_ok=True)

    a = build_alpha(fg, SCALE)
    a = np.clip(cv2.GaussianBlur(a, (0, 0), 0.55), 0, 1)

    # 경계 반투명 픽셀은 '가장 가까운 내부 색'으로 채워 흰 테두리(헤일로) 제거
    inner = fg.astype(bool)
    _, (iy, ix) = ndimage.distance_transform_edt(~inner, return_indices=True)
    F = rgb[iy, ix]
    del iy, ix
    w_edge = np.clip((0.94 - a) / 0.6, 0.0, 1.0)[:, :, None].astype(np.float32)
    col = np.clip(rgb * (1.0 - w_edge) + F * w_edge, 0, 255).astype(np.uint8)
    del F

    rgba = np.dstack([col, (a * 255.0).astype(np.uint8)])
    body = Image.fromarray(rgba, "RGBA").crop(
        Image.fromarray(rgba, "RGBA").getbbox()
    )
    body = body.filter(ImageFilter.UnsharpMask(radius=1.6, percent=28, threshold=2))
    body.save(os.path.join(ASSETS, "kitty_tumbler.png"))
    print("kitty_tumbler", body.size)

    # ---- 아이콘: 흰 원 + 분홍 링 배지에 전신을 담아 잘린 경계가 보이지 않게 ----
    side = 1024
    badge = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    ImageDraw.Draw(badge).ellipse((0, 0, side - 1, side - 1), fill=(255, 255, 255, 255))

    bw, bh = body.size
    fit = 0.86 * side
    scale = min(fit / bw, fit / bh)
    fw, fh_ = int(bw * scale), int(bh * scale)
    f = body.resize((fw, fh_), Image.LANCZOS)
    badge.alpha_composite(f, ((side - fw) // 2, (side - fh_) // 2))

    mask = Image.new("L", (side, side), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, side - 1, side - 1), fill=255)
    badge.putalpha(mask)
    ring = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse((9, 9, side - 10, side - 10), outline=(238, 158, 182, 255), width=22)
    badge.alpha_composite(ring)

    badge.resize((512, 512), Image.LANCZOS).save(os.path.join(ASSETS, "kitty_icon.png"))
    badge.resize((256, 256), Image.LANCZOS).save(os.path.join(ASSETS, "kitty_icon_256.png"))
    badge.resize((256, 256), Image.LANCZOS).save(
        os.path.join(ASSETS, "app_icon.ico"),
        sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)],
    )
    print("icons done")


if __name__ == "__main__":
    main()
