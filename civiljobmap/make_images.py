"""토목취업지도 채널 프로필(800x800) / 배너(2048x1152) 생성."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent / "images"
OUT.mkdir(exist_ok=True)

NAVY = (16, 37, 66)
NAVY2 = (24, 52, 92)
ORANGE = (255, 122, 26)
WHITE = (255, 255, 255)
SKY = (168, 196, 230)

BOLD = "C:/Windows/Fonts/malgunbd.ttf"
REG = "C:/Windows/Fonts/malgun.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def draw_pin_with_bridge(d, cx, top, w, color_pin, color_bridge, color_bg):
    """지도 핀 모양 + 안에 아치 교량 아이콘."""
    r = w / 2
    cy = top + r
    tip_y = top + w * 1.45
    # 핀 몸체: 원 + 아래 꼭짓점 삼각형
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color_pin)
    # 꼭짓점에서 원에 접하는 점으로 연결 (이음매 없이)
    D = tip_y - cy
    th = math.acos(r / D)
    d.polygon([
        (cx - r * math.sin(th), cy + r * math.cos(th)),
        (cx + r * math.sin(th), cy + r * math.cos(th)),
        (cx, tip_y),
    ], fill=color_pin)
    # 안쪽 원
    ir = r * 0.70
    d.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=color_bg)
    # 아치 교량
    bw = ir * 1.5
    deck_y = cy + ir * 0.18
    lw = max(4, int(w * 0.035))
    d.arc([cx - bw / 2, deck_y - ir * 0.75, cx + bw / 2, deck_y + ir * 0.75],
          start=180, end=360, fill=color_bridge, width=lw)
    d.line([cx - bw / 2 - ir * 0.08, deck_y, cx + bw / 2 + ir * 0.08, deck_y],
           fill=color_bridge, width=lw + 2)
    # 행어(수직재)
    for i in range(1, 6):
        x = cx - bw / 2 + bw * i / 6
        dx = (x - cx) / (bw / 2)
        y_arc = deck_y - ir * 0.75 * math.sqrt(max(0, 1 - dx * dx))
        d.line([x, y_arc, x, deck_y], fill=color_bridge, width=max(2, lw // 2))
    # 교각
    for x in (cx - bw / 2, cx + bw / 2):
        d.rectangle([x - lw / 2, deck_y, x + lw / 2, deck_y + ir * 0.35], fill=color_bridge)


def grid(d, w, h, step, color):
    for x in range(0, w, step):
        d.line([x, 0, x, h], fill=color, width=1)
    for y in range(0, h, step):
        d.line([0, y, w, y], fill=color, width=1)


def center_text(d, cx, y, text, f, fill):
    bbox = d.textbbox((0, 0), text, font=f)
    d.text((cx - (bbox[2] - bbox[0]) / 2 - bbox[0], y), text, font=f, fill=fill)
    return bbox[3] - bbox[1]


def make_profile():
    S = 800
    img = Image.new("RGB", (S, S), NAVY)
    d = ImageDraw.Draw(img)
    grid(d, S, S, 50, NAVY2)
    draw_pin_with_bridge(d, S / 2, 75, 300, ORANGE, WHITE, NAVY)
    f1 = font(BOLD, 84)
    center_text(d, S / 2, 520, "토목취업지도", f1, WHITE)
    img.save(OUT / "profile_800.png")


def make_banner():
    W, H = 2048, 1152
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    grid(d, W, H, 64, NAVY2)
    # 지도 경로 느낌의 주황 점선 (안전 영역 밖 장식)
    pts = [(0, 900), (300, 820), (520, 980), (800, 860)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        n = 18
        for i in range(0, n, 2):
            a, b = i / n, (i + 1) / n
            d.line([x1 + (x2 - x1) * a, y1 + (y2 - y1) * a,
                    x1 + (x2 - x1) * b, y1 + (y2 - y1) * b], fill=ORANGE, width=6)
    pts = [(1250, 300), (1500, 200), (1760, 290), (2048, 180)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        n = 18
        for i in range(0, n, 2):
            a, b = i / n, (i + 1) / n
            d.line([x1 + (x2 - x1) * a, y1 + (y2 - y1) * a,
                    x1 + (x2 - x1) * b, y1 + (y2 - y1) * b], fill=ORANGE, width=6)

    # 안전 영역 1235x338 (가로/세로 중앙): x 406~1641, y 407~745
    sx0, sy0 = (W - 1235) // 2, (H - 338) // 2
    # 핀 아이콘 (안전 영역 왼쪽)
    draw_pin_with_bridge(d, sx0 + 110, sy0 + 40, 170, ORANGE, WHITE, NAVY)
    # 제목
    tx = sx0 + 240
    d.text((tx, sy0 + 8), "토목취업지도", font=font(BOLD, 150), fill=WHITE)
    # 키워드 줄
    kw = ["도급순위", "연봉", "공채 예측", "지원자격"]
    f_kw = font(BOLD, 46)
    x = tx + 6
    y = sy0 + 222
    for i, k in enumerate(kw):
        bb = d.textbbox((0, 0), k, font=f_kw)
        tw = bb[2] - bb[0]
        d.rounded_rectangle([x, y, x + tw + 44, y + 72], radius=36, outline=ORANGE, width=4)
        d.text((x + 22 - bb[0], y + 36 - (bb[1] + bb[3]) / 2), k, font=f_kw, fill=WHITE)
        x += tw + 44 + 22
    # 하단 문구 (안전 영역 바로 아래, 데스크톱에서 보임)
    center_text(d, W / 2, sy0 + 338 + 40, "토목 재학생 · 취준생을 위한 사기업 · 공기업 취업 정보  |  매주 업로드",
                font(REG, 40), SKY)
    img.save(OUT / "banner_2048x1152.png")

    # 안전 영역 확인용 미리보기
    prev = img.copy()
    pd = ImageDraw.Draw(prev)
    pd.rectangle([sx0, sy0, sx0 + 1235, sy0 + 338], outline=(255, 0, 0), width=4)
    prev.save(OUT / "banner_preview_safearea.png")


if __name__ == "__main__":
    make_profile()
    make_banner()
    print("saved to", OUT)
