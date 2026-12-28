"""10장 1절: 회원과 주문 두 테이블에서 세 가지 무결성이 지키는 자리 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, diagram, table

MEMBER = [("1041", "언덕농원"), ("1042", "민지네 농장"), ("1043", "초록영농조합")]
ORDERS = [("20417", "1044", "shipping"), ("20418", "1042", "paid"), ("20419", "1402", "paid")]


def ring(d, x, y, w, rows, color):
    """칸 여러 개를 굵은 테두리로 묶는다. (x, y)는 묶음의 왼쪽 위다."""
    d.ax.add_patch(Rectangle((x, y - ROW_H * rows), w, ROW_H * rows, facecolor="none", edgecolor=d.P[color], lw=2.4, zorder=6))


def draw(d):
    P = d.P
    top = 24.5
    ox, mx = 1, 68
    oys = table(d, ox, top, "orders", ("id", "member_id", "status"), ORDERS, (10, 13, 12))
    mys = table(d, mx, top, "member", ("id", "name"), MEMBER, (10, 21))

    # 개체 무결성: 회원의 번호
    ring(d, mx, top - ROW_H, 10, 3, "accent")
    d.text(mx + 5, 5.8, "개체 무결성", size=11, weight="bold")
    d.text(mx + 5, 2.9, "비지 않고\n겹치지 않는다", size=9.5, color=P["dim"])
    d.ax.plot([mx + 5] * 2, [7.4, top - ROW_H * 4 - 0.4], color=P["accent"], lw=1.4)

    # 도메인 무결성: 주문의 상태
    ring(d, ox + 23, top - ROW_H, 12, 3, "accent")
    d.text(ox + 29, 5.8, "도메인 무결성", size=11, weight="bold")
    d.text(ox + 29, 2.9, "정해진 값만\n들어간다", size=9.5, color=P["dim"])
    d.ax.plot([ox + 29] * 2, [7.4, top - ROW_H * 4 - 0.4], color=P["accent"], lw=1.4)

    # 참조 무결성: 주문이 가리키는 회원
    d.path([(ox + 35.6, oys[1]), (mx - 0.4, mys[1])], lw=2.0)
    d.text(52, oys[1] + 7.6, "참조 무결성", size=11, weight="bold")
    d.text(52, oys[1] + 4.7, "가리키는 행이 있다", size=9.5, color=P["dim"])
    ring(d, ox, top - ROW_H * 3, 35, 1, "orange")
    d.arrow(ox + 35.6, oys[2], 50.5, oys[2] - 2.6, color=P["orange"], lw=1.8, ls="--")
    d.text(51.4, oys[2] - 2.7, "1402번 회원은 없다", size=9.5, color=P["orange"], ha="left")


diagram("10-integrity", draw, w=10, h=2.9, xmax=100, ymax=29)
