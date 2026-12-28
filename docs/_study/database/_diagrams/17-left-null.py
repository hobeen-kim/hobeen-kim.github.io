"""17장 3절: LEFT JOIN에서 짝이 하나, 없음, 셋인 회원이 저마다 몇 줄이 되는지 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

RH = 3.5  # 행 높이. 축 한 단위는 0.1인치다
MEMBER = [("1046", "바람골농장", [0]), ("1045", "들꽃마을", [1]), ("1044", "햇살농협", [2, 3, 4])]
ORDERS = [("20416", "1046"), None, ("20409", "1044"), ("20412", "1044"), ("20417", "1044")]


def cell(d, x, y, w, s, fc, ls="-", color=None, size=10):
    """칸 하나. (x, y)는 왼쪽 아래다."""
    d.ax.add_patch(Rectangle((x, y), w, RH, facecolor=fc, edgecolor=d.P["edge"],
                             linewidth=1.0, linestyle=ls, zorder=2))
    d.text(x + w / 2, y + RH / 2 - 0.1, s, size=size, color=color)


def head(d, x, top, title, names, widths):
    d.text(x, top + 1.4, title, size=10.5, ha="left")
    for w, s in zip(widths, names):
        cell(d, x, top - RH, w, s, d.P["gray"], size=9.5)
        x += w


def draw(d):
    P = d.P
    top, gap = 28.6, 0.9  # 결과의 행 사이를 띄워 선이 닿는 자리가 보이게 한다
    ys = [top - RH - 1.4 - (RH + gap) * i - RH / 2 for i in range(5)]

    mx, ox, rx = 1, 42, 74
    head(d, mx, top, "member (왼쪽)", ("id", "name"), (8, 15))
    head(d, ox, top, "orders (오른쪽)", ("id", "member_id"), (9, 12))
    head(d, rx, top, "결과", ("name", "id"), (15, 10))

    for no, name, lines in MEMBER:
        my = sum(ys[i] for i in lines) / len(lines)
        cell(d, mx, my - RH / 2, 8, no, P["blue"])
        cell(d, mx + 8, my - RH / 2, 15, name, P["blue"])
        for i in lines:
            y = ys[i]
            if ORDERS[i] is None:
                d.ax.plot([mx + 23.6, ox - 0.6], [my, y], color=P["edge"], lw=1.2, ls=(0, (3, 3)), zorder=1)
                cell(d, ox, y - RH / 2, 21, "짝 없음", P["bg"], ls=(0, (3, 3)), color=P["dim"])
                order = "NULL"
            else:
                d.arrow(mx + 23.4, my, ox - 0.3, y, lw=1.7)
                order = ORDERS[i][0]
                cell(d, ox, y - RH / 2, 9, order, P["blue"])
                cell(d, ox + 9, y - RH / 2, 12, ORDERS[i][1], P["blue"])
            d.arrow(ox + 21.4, y, rx - 0.3, y, lw=1.2, color=P["edge"])
            null = order == "NULL"
            cell(d, rx, y - RH / 2, 15, name, P["blue"])
            cell(d, rx + 15, y - RH / 2, 10, order, P["bg"] if null else P["blue"])


diagram("17-left-null", draw, w=10, h=3.2, xmax=100, ymax=32)
