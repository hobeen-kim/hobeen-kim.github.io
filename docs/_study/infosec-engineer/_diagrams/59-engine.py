"""CH59 1절 스노트가 패킷 하나를 처리하는 다섯 단계 (light/dark PNG)."""
from _common import diagram

STEPS = [
    ("패킷 수집", "지나가는 패킷을 받는다", False),
    ("디코더", "이더넷, IP, TCP의\n칸을 나눈다", False),
    ("전처리기", "조각을 모으고\n표기를 되돌린다", True),
    ("탐지 엔진", "규칙과 견준다", True),
    ("출력", "경보와 로그를 남긴다", False),
]
W, GAP = 16.6, 3.8


def draw(d):
    P = d.P
    x = (100 - W * 5 - GAP * 4) / 2
    for i, (name, role, hot) in enumerate(STEPS):
        d.box(x, 1.4, W, 11.4, P["blue"], ec=P["accent"] if hot else None, lw=2.4 if hot else 1.4)
        d.text(x + W / 2, 9.6, name, size=12.5, weight="bold")
        d.text(x + W / 2, 4.7, role, size=10)
        if i < 4:
            d.arrow(x + W + 0.4, 7.1, x + W + GAP - 0.4, 7.1)
        if name == "탐지 엔진":
            d.box(x + 2.3, 17.4, W - 4.6, 5.2, P["gray"])
            d.text(x + W / 2, 20.0, "규칙 파일", size=11)
            d.arrow(x + W / 2, 17.0, x + W / 2, 13.2)
        x += W + GAP


diagram("59-engine", draw, w=12, h=2.9, ymax=24)
