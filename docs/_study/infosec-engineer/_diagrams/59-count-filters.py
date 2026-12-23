"""CH59 4절 60초에 열 번 맞았을 때 유형마다 경보가 울리는 자리 (light/dark PNG)."""
from matplotlib.patches import Ellipse

from _common import diagram

N, COUNT = 10, 3
ROWS = [
    ("type limit", "처음 3번만", [k for k in range(1, N + 1) if k <= COUNT]),
    ("type threshold", "3번마다", [k for k in range(1, N + 1) if k % COUNT == 0]),
    ("type both", "3번이 차면 한 번", [COUNT]),
    ("detection_filter", "3번을 넘은 뒤부터", [k for k in range(1, N + 1) if k > COUNT]),
]
W, H, YMAX = 12, 4.0, 37
LEFT, STEP, ROW = 35.0, 5.2, 7.4


def draw(d):
    P, ax = d.P, d.ax
    ry = 1.55 * (W / 100) / (H / YMAX)
    top = 27.4
    d.text(LEFT - 3.4, 33.6, "규칙이 맞은 차례", size=10.5, color=P["dim"], ha="right")
    d.text(94.5, 33.6, "경보", size=10.5, color=P["dim"])
    for k in range(1, N + 1):
        d.text(LEFT + STEP * (k - 1), 33.6, str(k), size=11, color=P["dim"])
    for r, (name, rule, hits) in enumerate(ROWS):
        y = top - ROW * r
        if r == 3:
            ax.plot([1.5, 98.5], [y + ROW / 2] * 2, color=P["edge"], lw=1.0, ls=":", zorder=1)
        d.text(1.8, y, name, size=11.5, ha="left")
        d.text(18.6, y, rule, size=10.5, color=P["dim"], ha="left")
        ax.plot([LEFT, LEFT + STEP * (N - 1)], [y, y], color=P["edge"], lw=1.2, zorder=1)
        for k in range(1, N + 1):
            hot = k in hits
            ax.add_patch(Ellipse((LEFT + STEP * (k - 1), y), 3.1, 2 * ry, facecolor=P["accent" if hot else "bg"],
                                 edgecolor=P["accent" if hot else "edge"], lw=1.6, zorder=5))
        d.text(94.5, y, f"{len(hits)}번", size=12)


diagram("59-count-filters", draw, w=W, h=H, ymax=YMAX)
