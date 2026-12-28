"""13장 2절: OFFSET은 앞의 10만 행을 읽고 버리고, 마지막 번호 뒤에서 이어 읽으면 스무 행만 읽는 차이 (light/dark PNG).

옛 04-offset-keyset.py를 고쳐 쓴 것이다. 읽은 자리는 청록으로 칠한다. 읽은 행 수는 shop_big에서 Handler_read로 잰 값이다.
"""
from matplotlib.patches import Rectangle

from _common import diagram

X0, X1, X2 = 1, 78, 82  # 줄의 시작, 버리는 자리의 끝, 돌려주는 스무 행의 끝
H = 4.6


def bar(d, y, title, query, read):
    P = d.P
    d.text(X0, y + H + 5.4, title, size=11, ha="left")
    d.text(X0, y + H + 2.4, query, size=10, color=P["dim"], ha="left")
    d.ax.add_patch(Rectangle((X0, y), X1 - X0, H, facecolor=P["accent"] if read else P["bg"], edgecolor=P["accent"] if read else P["edge"],
                             lw=1.0, ls="-" if read else (0, (4, 4)), zorder=2))
    d.ax.add_patch(Rectangle((X1, y), X2 - X1, H, facecolor=P["accent"], edgecolor=P["accent"], lw=1.0, zorder=3))
    d.text((X0 + X1) / 2, y + H / 2 - 0.1, "100,000행: 읽고 버린다" if read else "100,000행: 읽지 않는다", size=10.5,
           color=P["bg"] if read else P["dim"])
    if read:
        d.ax.plot([X1, X1], [y, y + H], color=P["bg"], lw=2.0, zorder=5)
    # 돌려주는 스무 행의 자리
    d.ax.plot([X1 + 0.3, X1 + 0.3, X2 - 0.1, X2 - 0.1], [y + H + 0.5, y + H + 1.2, y + H + 1.2, y + H + 0.5], color=P["text"], lw=1.2, zorder=4)
    d.text((X1 + X2) / 2, y + H + 2.5, "돌려준 20행", size=9.5)


def draw(d):
    P = d.P
    for y, title, query, read, n in ((18.6, "10만 행을 건너뛰고 달라", "LIMIT 20 OFFSET 100000", True, "100,020"),
                                     (3.2, "900001번보다 작은 것부터 달라", "WHERE id < 900001 … LIMIT 20", False, "20")):
        bar(d, y, title, query, read)
        d.text(X2 + 1.8, y + H / 2 - 0.1, f"읽은 행 {n}", size=10.5, ha="left")
        d.text(X0, y - 1.8, "1000000번", size=9, color=P["dim"], ha="left")
        d.text(X1, y - 1.8, "900000번", size=9, color=P["dim"], ha="left")


diagram("13-offset-cursor", draw, w=10, h=3.05, xmax=100, ymax=30.5)
