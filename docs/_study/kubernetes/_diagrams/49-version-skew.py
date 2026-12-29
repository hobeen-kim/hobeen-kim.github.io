"""49장 1절: API 서버가 1.38일 때 다른 부품이 있어도 되는 판의 범위 (light/dark PNG)."""
from _common import diagram

VERSIONS = ["1.39", "1.38", "1.37", "1.36", "1.35", "1.34"]
TOP, ROW = 36, 5.6
# 이름, 색, 가장 높은 판의 줄, 가장 낮은 판의 줄
PARTS = [
    ("API 서버", "purple", 1, 1),
    ("컨트롤러 매니저\n스케줄러", "purple", 1, 2),
    ("kubelet\nkube-proxy", "blue", 1, 4),
    ("kubectl", "gray", 0, 2),
]


def draw(d):
    P = d.P
    for i, v in enumerate(VERSIONS):
        y = TOP - i * ROW
        here = v == "1.38"
        d.text(8, y - ROW / 2, v, size=11.5, color=P["accent"] if here else P["dim"])
        d.ax.plot([13, 98], [y, y], color=P["edge"], lw=0.8, ls=(0, (2, 4)), zorder=1)
    d.ax.plot([13, 98], [TOP - 6 * ROW] * 2, color=P["edge"], lw=0.8, ls=(0, (2, 4)), zorder=1)
    for i, (name, color, hi, lo) in enumerate(PARTS):
        x = 16 + i * 21.2
        d.text(x + 9, 40.4, name, size=11)
        d.box(x, TOP - (lo + 1) * ROW + 0.7, 18, (lo - hi + 1) * ROW - 1.4, P[color],
              ec=P["accent"] if i == 0 else None, lw=2.4 if i == 0 else 1.4)
        n = lo - hi
        label = "기준" if i == 0 else ("하나 아래까지" if i == 1 else "셋 아래까지" if i == 2 else "하나 위아래")
        d.text(x + 9, TOP - (hi + lo + 1) / 2 * ROW, label, size=10.5)


diagram("49-version-skew", draw, w=11, h=4.8, ymax=43.5)
