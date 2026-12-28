"""37장 2절: 취소된 주문 29,221건에서 회원 1만 번까지의 최근 스무 건을 찾을 때, 인덱스 두 가지가 읽는 자리 (light/dark PNG).

청록으로 칠한 곳이 읽은 자리다. 위는 5,324개(18%), 아래는 112개(0.4%)인데 아래는 보이도록 넓혀 그렸다.
"""
from matplotlib.patches import Rectangle

from _common import diagram

X0, W, H, DONE = 1, 62, 5.0, 9


def lane(d, y, columns, left, right, spans, back, note):
    P = d.P
    d.text(X0, y + H + 3.6, columns, size=11, ha="left")
    d.ax.add_patch(Rectangle((X0, y), W, H, facecolor=P["green"], edgecolor="none", zorder=2))
    a, b = spans
    d.ax.add_patch(Rectangle((X0 + a, y), b - a, H, facecolor=P["accent"], alpha=0.42, edgecolor="none", zorder=3))
    d.ax.add_patch(Rectangle((X0, y), W, H, facecolor="none", edgecolor=P["edge"], lw=1.1, zorder=4))
    d.ax.add_patch(Rectangle((X0 + W + 0.6, y), DONE, H, facecolor=P["bg"], edgecolor=P["edge"], lw=1.1, ls=(0, (4, 3)), zorder=2))
    d.text(X0 + W + 0.6 + DONE / 2, y + H / 2 - 0.1, "done …", size=10, color=P["dim"])
    d.text(X0 + W / 2, y + H / 2 - 0.1, "canceled 29,221개", size=10.5)
    d.text(X0, y - 1.7, left, size=9.5, color=P["dim"], ha="left")
    d.text(X0 + W, y - 1.7, right, size=9.5, color=P["dim"], ha="right")
    if back:
        d.arrow(X0 + W, y + H + 1.2, X0 + W - 4.0, y + H + 1.2, lw=2.0)
    else:
        d.arrow(X0 + a, y + H + 1.2, X0 + b, y + H + 1.2, lw=2.0)
    d.text(X0 + W + DONE + 3.0, y + H / 2 - 0.1, note, size=10.5, ha="left")


def draw(d):
    lane(d, 19.4, "(status, member_id, ordered_at)", "회원 1번", "회원 300,000번",
         (0, W * 5324 / 29221), False, "5,324개를 읽고 정렬한다")
    lane(d, 4.4, "(status, ordered_at, member_id)", "2025년 1월", "2026년 12월",
         (W - 1.6, W), True, "112개를 읽고 멈춘다")


diagram("37-sort-before-range", draw, w=10, h=3.0, xmax=100, ymax=30)
