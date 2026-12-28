"""67장 3절: 같은 네 행을 행으로 저장한 것과 열로 저장한 것. 지역마다 금액을 더할 때 읽는 칸을 칠했다."""
from matplotlib.patches import FancyBboxPatch, Rectangle

from _common import diagram

COLS = ["order_id", "region", "kind", "qty", "amount"]
ROWS = [("804080", "전남", "비료", "44", "404800"), ("804081", "충남", "모종", "37", "44400"),
        ("804082", "경기", "비료", "28", "243600"), ("804084", "경남", "모종", "10", "35000")]
W = (9.4, 7.4, 7.4, 5.4, 9.0)
NEED = {1, 4}
H = 3.8


def cell(d, x, y, w, s, read):
    P = d.P
    d.ax.add_patch(Rectangle((x, y), w, H, facecolor=P["blue"], edgecolor=P["edge"], lw=1.0, zorder=2))
    if read:
        d.ax.add_patch(Rectangle((x, y), w, H, facecolor=P["accent"], edgecolor=P["edge"], lw=1.0, alpha=0.45, zorder=3))
    d.text(x + w / 2, y + H / 2 - 0.1, s, size=9.5)


def group(d, x, y, w, h):
    d.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.8", linewidth=1.3,
                                  edgecolor=d.P["dim"], facecolor="none", linestyle=(0, (4, 3)), zorder=1))


def draw(d):
    P = d.P
    d.text(22.5, 31.4, "행으로 저장", size=11)
    d.text(76, 31.4, "컬럼으로 저장", size=11)
    x = 3
    for c, w in zip(COLS, W):
        d.text(x + w / 2, 27.4, c, size=9, color=P["dim"])
        x += w
    for r, row in enumerate(ROWS):
        x, y = 3, 21.0 - r * (H + 0.9)
        for w, v in zip(W, row):
            cell(d, x, y, w, v, True)
            x += w
    group(d, 1.4, 5.0, sum(W) + 3.2, 21.0)
    d.text(1.4 + (sum(W) + 3.2) / 2, 2.4, "페이지 하나", size=9.5, color=P["dim"])

    x = 52
    for c, (name, w) in enumerate(zip(COLS, W)):
        d.text(x + w / 2, 27.4, name, size=9, color=P["dim"])
        for r, row in enumerate(ROWS):
            cell(d, x, 21.0 - r * (H + 0.0) - 0.0, w, row[c], c in NEED)
        group(d, x - 0.7, 8.8, w + 1.4, 17.0)
        x += w + 2.3
    d.text(76, 2.4, "컬럼마다 따로", size=9.5, color=P["dim"])


diagram("67-row-vs-column", draw, w=11, h=3.7, xmax=102, ymax=34.3)
