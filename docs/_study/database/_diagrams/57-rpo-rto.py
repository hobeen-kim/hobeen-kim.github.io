"""57장 4절: 사고의 왼쪽이 잃는 만큼(RPO), 오른쪽이 멈추는 만큼(RTO) (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram


def draw(d):
    P = d.P
    y, h = 9.0, 5.0
    a, b, c = 30, 50, 88
    for x, w, fill in ((4, a - 4, "blue"), (a, b - a, "brown"), (b, c - b, "chip")):
        d.ax.add_patch(Rectangle((x, y), w, h, facecolor=P[fill], edgecolor=P["edge"], lw=1.1, zorder=3))
    d.text((4 + a) / 2, y + h / 2, "되살아나는 주문", size=10.5)
    d.text((a + b) / 2, y + h / 2, "잃는 만큼", size=10.5)
    d.text((b + c) / 2, y + h / 2, "멈추는 만큼", size=10.5)
    d.arrow(c, y + h / 2, 97, y + h / 2, color=P["edge"], lw=1.4)
    for x, s, color in ((a, "마지막으로\n옮겨 둔 때", "accent"), (b, "사고", "orange"), (c, "다시 여는 때", "accent")):
        d.ax.plot([x, x], [y - 1.0, y + h + 1.6], color=P[color], lw=2.2, zorder=5)
        d.text(x, y + h + (4.0 if "\n" in s else 3.2), s, size=10.5, color=P[color])
    for x1, x2, s in ((a, b, "RPO\n5분 안쪽으로"), (b, c, "RTO\n2시간 안쪽으로")):
        d.ax.annotate("", (x1 + 0.5, y - 2.6), (x2 - 0.5, y - 2.6),
                      arrowprops=dict(arrowstyle="<|-|>", color=P["dim"], lw=1.4, shrinkA=0, shrinkB=0))
        d.text((x1 + x2) / 2, y - 5.8, s, size=10.5)


diagram("57-rpo-rto", draw, w=10, h=2.3, xmax=100, ymax=23)
