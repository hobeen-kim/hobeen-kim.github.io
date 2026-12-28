"""33장 3절: 흩어진 페이지를 하나씩 찾아가 읽기와, 붙어 있는 페이지를 이어서 읽기."""
from _common import diagram, plt, badge

N, W, X0 = 32, 2.7, 16.5


def strip(d, y, hot):
    P = d.P
    for i in range(N):
        d.ax.add_patch(plt.Rectangle((X0 + i * W, y), W * 0.86, 4.2, facecolor=P["accent"] if i in hot else P["blue"],
                                     edgecolor=P["edge"], lw=0.7, zorder=3))


def cx(i):
    return X0 + i * W + W * 0.43


def draw(d):
    P = d.P
    d.text(1, 20.6, "흩어 읽기", size=11.5, ha="left")
    order = [21, 4, 28, 11, 16]
    strip(d, 18.5, set(order))
    for k, (a, b) in enumerate(zip(order, order[1:])):
        d.arrow(cx(a), 22.9, cx(b), 22.9, lw=1.5, rad=(0.32 if b < a else -0.32) * min(1.0, 14 / abs(a - b)))
    for n, i in enumerate(order, 1):
        badge(d, cx(i), 16.4, n)

    d.text(1, 6.6, "이어 읽기", size=11.5, ha="left")
    strip(d, 4.5, set(range(6, 22)))
    d.arrow(cx(6), 10.6, cx(21), 10.6, lw=2.4)
    badge(d, cx(6), 2.4, 1)


diagram("33-random-sequential", draw, w=10.4, h=3.2, xmax=104, ymax=32)
