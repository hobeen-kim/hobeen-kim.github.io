"""17장 2절: 최근 주문 다섯 건이 저마다 회원을 만나 짝 다섯이 되고, 짝 하나가 결과의 한 행이 되는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

RH = 3.5  # 행 높이. 축 한 단위는 0.1인치다
ORDERS = [("20418", "1042"), ("20417", "1044"), ("20416", "1046"), ("20415", "1043"), ("20414", "1042")]
MEMBER = [("1041", "언덕농원"), ("1042", "민지네 농장"), ("1043", "초록영농조합"),
          ("1044", "햇살농협"), ("1045", "들꽃마을"), ("1046", "바람골농장")]
NAMES = dict(MEMBER)


def cell(d, x, y, w, s, fc, color=None, size=10):
    """칸 하나. (x, y)는 왼쪽 아래다."""
    d.ax.add_patch(Rectangle((x, y), w, RH, facecolor=fc, edgecolor=d.P["edge"],
                             linewidth=1.0, zorder=2))
    d.text(x + w / 2, y + RH / 2 - 0.1, s, size=size, color=color)


def table(d, x, top, title, head, rows, widths, dim=()):
    """제목과 머리칸과 행을 그리고, 행마다 가운데 y를 돌려준다. dim에 든 행은 흐리게 그린다."""
    P = d.P
    d.text(x, top + 1.4, title, size=10.5, ha="left")
    y = top - RH
    for r, row in enumerate([head] + rows):
        cx = x
        for w, s in zip(widths, row):
            if r == 0:
                cell(d, cx, y, w, s, P["gray"], size=9.5)
            elif r - 1 in dim:
                cell(d, cx, y, w, s, P["bg"], color=P["dim"])
            else:
                cell(d, cx, y, w, s, P["blue"])
            cx += w
        y -= RH
    return [top - RH * (i + 1.5) for i in range(len(rows))]


def badge(d, x, y, n):
    d.ax.text(x, y, str(n), fontsize=8.5, color=d.P["bg"], ha="center", va="center", zorder=8,
              fontweight="bold", bbox=dict(boxstyle="circle,pad=0.28", fc=d.P["accent"], ec="none"))


def draw(d):
    top = 26.0
    used = {no for _, no in ORDERS}
    unmatched = [i for i, (no, _) in enumerate(MEMBER) if no not in used]
    oy = table(d, 1, top, "orders", ("id", "member_id"), ORDERS, (9, 12))
    my = table(d, 40, top, "member", ("id", "name"), MEMBER, (8, 16), dim=unmatched)
    ry = table(d, 74, top, "결과", ("id", "name"), [(o, NAMES[m]) for o, m in ORDERS], (9, 16))
    at = {no: my[i] for i, (no, _) in enumerate(MEMBER)}
    for n, (_, no) in enumerate(ORDERS):
        x1, x2 = 22, 39.7
        d.arrow(x1 + 1.2, oy[n], x2, at[no], lw=1.7)
        badge(d, x1 + 1.6, oy[n], n + 1)
        badge(d, 71.6, ry[n], n + 1)


diagram("17-inner-pairs", draw, w=10, h=2.95, xmax=100, ymax=29.5)
