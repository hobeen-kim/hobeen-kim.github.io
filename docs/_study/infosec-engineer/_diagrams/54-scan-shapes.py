"""CH54 5절 로그에서 본 세 모양: 포트 스캔(세로), 포트 스윕(가로), 분산 스캔 (light/dark PNG)."""
from matplotlib.patches import Ellipse, Rectangle

from _common import diagram

SIZE = 11
HOSTS = ["web", "mail", "ns", "ftp"]
PORTS = ["23", "445", "3306", "3389"]
CELL_W, CELL_H = 5.4, 5.6
PANELS = [
    ("포트 스캔", "한 곳의 여러 포트", {(0, r): "" for r in range(4)}),
    ("포트 스윕", "여러 곳의 한 포트", {(c, 1): "" for c in range(4)}),
    ("분산 스캔", "여러 출발지가 나눠서", {(0, 0): "가", (0, 1): "나", (0, 2): "다", (0, 3): "라"}),
]


def draw(d):
    P = d.P
    fw, fh = d.fig.get_size_inches()
    ratio = (fw / 100) / (fh / 36)
    for n, (name, what, dots) in enumerate(PANELS):
        x0, y0 = 8.4 + n * 32.6, 1.6
        width, height = CELL_W * 4, CELL_H * 4
        d.text(x0 + width / 2, 33.6, name, size=SIZE + 1, weight="bold")
        d.text(x0 + width / 2, 30.4, what, size=SIZE - 0.5, color=P["dim"])
        for c, host in enumerate(HOSTS):
            d.text(x0 + CELL_W * (c + 0.5), y0 + height + 1.7, host, size=SIZE - 0.5)
        for r, port in enumerate(PORTS):
            d.text(x0 - 0.9, y0 + height - CELL_H * (r + 0.5), port, size=SIZE - 0.5, ha="right")
        for c in range(4):
            for r in range(4):
                x, y = x0 + CELL_W * c, y0 + height - CELL_H * (r + 1)
                hit = (c, r) in dots
                d.ax.add_patch(Rectangle(
                    (x, y), CELL_W, CELL_H, facecolor=P["brown"] if hit else P["chip"], edgecolor=P["edge"], lw=1.0, zorder=2))
                if hit:
                    d.ax.add_patch(Ellipse((x + CELL_W / 2, y + CELL_H / 2), 2.9, 2.9 * ratio,
                                           facecolor=P["orange"], edgecolor="none", zorder=4))
                    if dots[(c, r)]:
                        d.text(x + CELL_W / 2, y + CELL_H / 2 - 0.1, dots[(c, r)], size=SIZE - 1.5, color=P["bg"], weight="bold")


diagram("54-scan-shapes", draw, w=10.2, h=3.9, ymax=36)
