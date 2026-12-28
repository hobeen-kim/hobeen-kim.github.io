"""35장 4절: 끝에 이어 붙이기와 가운데 끼워 넣기. 한 페이지에 여섯 행이 들어간다고 치고 그렸다."""
from _common import diagram, plt

SW, SH = 4.3, 4.6


def page(d, x, y, keys, new=()):
    P = d.P
    d.box(x - 0.6, y - 0.6, 6 * SW + 1.2, SH + 1.2, P["chip"], lw=1.4)
    for i in range(6):
        k = keys[i] if i < len(keys) else None
        fc = P["bg"] if k is None else (P["accent"] if k in new else P["blue"])
        d.ax.add_patch(plt.Rectangle((x + i * SW, y), SW, SH, facecolor=fc, edgecolor=P["edge"], lw=0.8,
                                     ls=(0, (3, 3)) if k is None else "-", zorder=3))
        if k is not None:
            d.text(x + i * SW + SW / 2, y + SH / 2, str(k), size=10, color=P["bg"] if k in new else None)


def draw(d):
    P = d.P
    d.text(1, 50.5, "차례대로 커지는 번호", size=11.5, ha="left")
    page(d, 1.8, 41.5, [1, 2, 3, 4, 5, 6])
    page(d, 30, 41.5, [7, 8, 9, 10])
    d.arrow(15, 40.2, 15, 35.6, lw=2.0)
    d.text(17, 37.9, "11, 12, 13을 넣는다", size=10.5, ha="left")
    page(d, 1.8, 29.5, [1, 2, 3, 4, 5, 6])
    page(d, 30, 29.5, [7, 8, 9, 10, 11, 12], new=(11, 12))
    page(d, 58.2, 29.5, [13], new=(13,))

    d.ax.plot([0.5, 87.5], [26, 26], color=P["edge"], lw=1.0, ls=(0, (4, 4)))

    d.text(1, 23, "아무 차례로나 오는 번호", size=11.5, ha="left")
    page(d, 1.8, 14, [12, 25, 38, 51, 64, 77])
    page(d, 30, 14, [80, 83, 86, 90, 95, 98])
    d.arrow(15, 12.7, 15, 8.1, lw=2.0)
    d.text(17, 10.4, "40을 넣는다", size=10.5, ha="left")
    page(d, 1.8, 2, [12, 25, 38, 40], new=(40,))
    page(d, 30, 2, [51, 64, 77])
    page(d, 58.2, 2, [80, 83, 86, 90, 95, 98])


diagram("35-split", draw, w=9.4, h=5.6, xmax=88, ymax=53)
