"""11장 3절: 김제 평야의 한 들(2.4 km x 2.4 km)을 찍은 Sentinel-2 사진. 라이트와 다크는 바탕과 글자만 다르다.

11-gimje-tiles.png: 위 줄은 자연색, 아래 줄은 NDVI. 왼쪽부터 2026년 5월 16일, 8월 4일, 10월 8일, 10월 28일.
한 점이 10 m인 240 x 240칸을 그대로 담았다. Contains modified Copernicus Sentinel data 2026.
"""
import os

from PIL import Image, ImageDraw, ImageFont

from _common import OUT_DIR, PALETTES

HERE = os.path.dirname(os.path.abspath(__file__))
# 색마다 아래 두 비트를 지운다. 눈에는 같아 보이고(255단계에서 많아야 2) 파일은 3분의 2로 준다
TILES = Image.open(os.path.join(HERE, "11-gimje-tiles.png")).convert("RGB").point(lambda v: (v & 0xFC) + 2)
K, GAP, HEAD, PAD = 3, 14, 58, 12                 # 한 점을 몇 배로 키우나, 사이 틈, 날짜 줄의 높이, 바깥 여백
SIDE = 240 * K
STOPS = [(-0.4, "#2f6690"), (-0.05, "#9fb8c8"), (0.05, "#cbb596"), (0.2, "#e3d2a4"), (0.35, "#eee8a9"),
         (0.5, "#b9d36c"), (0.65, "#7bb84f"), (0.8, "#2f8a3e"), (0.95, "#0b4a24")]


def font(size, bold=False):
    return ImageFont.truetype("/System/Library/Fonts/AppleSDGothicNeo.ttc", size, index=6 if bold else 0)


def shade(v):
    rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if v <= b:
            t = max(0, (v - a) / (b - a))
            return tuple(round(x + (y - x) * t) for x, y in zip(rgb(ca), rgb(cb)))
    return tuple(rgb(STOPS[-1][1]))


def compose(name, rows):
    for theme, P in PALETTES.items():
        w = 2 * SIDE + GAP + 2 * PAD
        h = PAD + len(rows) * (HEAD + SIDE + GAP) + 92
        im = Image.new("RGB", (w, h), P["bg"])
        dr = ImageDraw.Draw(im)
        for r, (col, title) in enumerate(rows):
            y = PAD + r * (HEAD + SIDE + GAP)
            dr.text((PAD, y + HEAD / 2 - 4), title, font=font(32, True), fill=P["text"], anchor="lm")
            for c, kind in enumerate(("자연색", "NDVI")):
                x = PAD + c * (SIDE + GAP)
                dr.text((x + SIDE, y + HEAD / 2 - 4), kind, font=font(29), fill=P["dim"], anchor="rm")
                tile = TILES.crop((col * 240, c * 240, col * 240 + 240, c * 240 + 240))
                im.paste(tile.resize((SIDE, SIDE), Image.NEAREST), (x, y + HEAD))
        x, y = PAD + 22, PAD + HEAD + SIDE - 28                       # 500 m = 50칸
        dr.rectangle([x - 12, y - 46, x + 50 * K + 12, y + 16], fill="#000000")
        dr.rectangle([x, y, x + 50 * K, y + 6], fill="#ffffff")
        dr.text((x, y - 22), "500 m", font=font(27), fill="#ffffff", anchor="lm")
        x0, y0, bw = PAD + 104, h - 78, w - 2 * PAD - 150
        dr.text((PAD, y0 + 13), "NDVI", font=font(29), fill=P["text"], anchor="lm")
        for i in range(bw):
            dr.line([x0 + i, y0, x0 + i, y0 + 26], fill=shade(-0.4 + 1.35 * i / bw))
        for v in (-0.4, -0.2, 0, 0.2, 0.4, 0.6, 0.8):
            px = x0 + (v + 0.4) / 1.35 * bw
            dr.line([px, y0 + 26, px, y0 + 33], fill=P["edge"], width=2)
            dr.text((px, y0 + 51), f"{v:.1f}", font=font(27), fill=P["dim"], anchor="mm")
        out = os.path.join(OUT_DIR, f"{name}-{theme}.png")
        im.save(out, optimize=True)
        print("saved", out, im.size, os.path.getsize(out) // 1024, "KB")


compose("11-gimje-may-aug", [(0, "5월 16일, 모내기 전"), (1, "8월 4일, 한여름")])
compose("11-gimje-oct", [(2, "10월 8일, 익을 때"), (3, "10월 28일, 벤 뒤")])
