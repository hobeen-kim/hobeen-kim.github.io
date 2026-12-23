"""CH38 1절 서비스 모델마다 고객과 제공자가 맡는 층 (light/dark PNG)."""
from _common import diagram

MODELS = ["온프레미스", "IaaS", "PaaS", "SaaS"]
# 층마다 네 모델에서 맡는 쪽
LAYERS = [
    ("응용 프로그램", ["고객", "고객", "나눔", "나눔"]),
    ("네트워크 통제", ["고객", "고객", "나눔", "제공자"]),
    ("운영체제", ["고객", "고객", "제공자", "제공자"]),
    ("물리 서버와 시설", ["고객", "제공자", "제공자", "제공자"]),
]
COLOR = {"고객": "blue", "나눔": "purple", "제공자": "gray"}
LEFT, COL, GAP, ROW = 18.0, 19.5, 1.0, 7.0


def draw(d):
    P = d.P
    for i, model in enumerate(MODELS):
        d.text(LEFT + i * (COL + GAP) + COL / 2, 45.6, model, size=12.5, weight="bold")
    y = 35.6
    d.text(LEFT - 2, y + ROW / 2, "자료, 설정, 계정", size=12, ha="right")
    d.box(LEFT, y, 4 * COL + 3 * GAP, ROW, P["blue"], ec=P["accent"], lw=2.4)
    d.text(LEFT + (4 * COL + 3 * GAP) / 2, y + ROW / 2, "어느 모델에서나 고객", size=12.5)
    for name, owners in LAYERS:
        y -= ROW + 1.4
        d.text(LEFT - 2, y + ROW / 2, name, size=12, ha="right")
        for i, owner in enumerate(owners):
            x = LEFT + i * (COL + GAP)
            d.box(x, y, COL, ROW, P[COLOR[owner]])
            d.text(x + COL / 2, y + ROW / 2, owner, size=12)


diagram("38-responsibility", draw, w=10.5, h=5.0, ymax=49)
