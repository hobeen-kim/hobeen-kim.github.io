"""17장 2절: 주문 한 행을 회원 여섯 행에 대어 보고, 짝이 된 두 행을 옆으로 이어 붙이는 과정 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

RH = 3.5  # 행 높이. 축 한 단위는 0.1인치다
MEMBER = [("1041", "언덕농원"), ("1042", "민지네 농장"), ("1043", "초록영농조합"),
          ("1044", "햇살농협"), ("1045", "들꽃마을"), ("1046", "바람골농장")]
HIT = 1
# 이어 붙인 행: (컬럼, 값, 폭, SELECT가 고른 칸인가)
LEFT = [("id", "20418", 9, True), ("member_id", "1042", 12, False),
        ("ordered_at", "2026-12-19 18:40", 18, True), ("status", "paid", 8, False)]
RIGHT = [("id", "1042", 7, False), ("name", "민지네 농장", 14, True), ("region", "전북", 8, False),
         ("email", "minji@…", 10, False), ("joined_on", "2026-01-15", 12, False)]


def cell(d, x, y, w, s, fc, ec=None, lw=1.0, ls="-", color=None, size=10, weight="normal", z=2):
    """칸 하나. (x, y)는 왼쪽 아래다."""
    d.ax.add_patch(Rectangle((x, y), w, RH, facecolor=fc, edgecolor=ec or d.P["edge"],
                             linewidth=lw, linestyle=ls, zorder=z))
    d.text(x + w / 2, y + RH / 2 - 0.1, s, size=size, color=color, weight=weight)


def wide(d, x, y, cols):
    P = d.P
    for name, value, w, _ in cols:
        cell(d, x, y + RH, w, name, P["gray"], size=9)
        cell(d, x, y, w, value, P["blue"], size=9.5)
        x += w
    return x


def pick(d, x, y, cols):
    for _, _, w, chosen in cols:
        if chosen:
            d.ax.add_patch(Rectangle((x, y), w, RH, facecolor="none", edgecolor=d.P["accent"],
                                     linewidth=2.6, zorder=6))
        x += w


def draw(d):
    P = d.P
    top = 43.2

    # 손에 든 주문 한 행
    ox, oy = 2, top - 4 * RH
    d.text(ox, oy + 2 * RH + 1.6, "orders의 한 행", size=10.5, weight="bold", ha="left")
    for name, value, x, w in (("id", "20418", ox, 9), ("member_id", "1042", ox + 9, 12)):
        cell(d, x, oy + RH, w, name, P["gray"], size=9.5)
        cell(d, x, oy, w, value, P["blue"])

    # 회원 여섯 행
    mx = 53
    d.text(mx, top + 0.2, "member", size=10.5, weight="bold", ha="left")
    y = top - 1.6 - RH
    cell(d, mx, y, 9, "id", P["gray"], size=9.5)
    cell(d, mx + 9, y, 17, "name", P["gray"], size=9.5)
    for i, (no, name) in enumerate(MEMBER):
        y -= RH
        hit = i == HIT
        fc = P["blue"] if hit else P["bg"]
        for x, w, s in ((mx, 9, no), (mx + 9, 17, name)):
            cell(d, x, y, w, s, fc, color=None if hit else P["dim"])
        mid = y + RH / 2
        if hit:
            d.arrow(ox + 21.4, oy + RH / 2, mx - 0.3, mid, lw=2.0)
            hit_y = y
        else:
            d.ax.plot([ox + 21.4, mx - 0.6], [oy + RH / 2, mid], color=P["edge"], lw=0.9,
                      ls=(0, (3, 3)), zorder=1)
        d.text(mx + 27.6, mid - 0.1, "같다: 짝이 된다" if hit else "다르다", size=10,
               color=P["accent"] if hit else P["dim"], weight="bold" if hit else "normal", ha="left")

    # 짝이 된 두 행이 내려와 나란히 선다
    wy = 3.2
    d.arrow(ox + 10.5, oy - 0.5, ox + 10.5, wy + 2 * RH + 2.9, lw=1.6)
    d.path([(89.5, hit_y + RH / 2), (94, hit_y + RH / 2), (94, wy + 2 * RH + 0.7)], lw=1.6)
    end = wide(d, 1, wy, LEFT)
    wide(d, end, wy, RIGHT)
    pick(d, 1, wy, LEFT)
    pick(d, end, wy, RIGHT)
    d.ax.plot([end, end], [wy - 0.9, wy + 2 * RH + 0.9], color=P["text"], lw=1.6, zorder=7)
    d.text(1, wy + 2 * RH + 1.5, "orders에서 온 칸", size=9.5, color=P["dim"], ha="left")
    d.text(end + 1, wy + 2 * RH + 1.5, "member에서 온 칸", size=9.5, color=P["dim"], ha="left")
    d.text(99, 1.2, "굵은 테두리: SELECT가 고른 칸", size=9.5, color=P["accent"], ha="right")


diagram("17-one-row", draw, w=10, h=4.6, xmax=100, ymax=46)
