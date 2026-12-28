"""5장 2절: 회원 테이블 하나에 튜플, 속성, 도메인, 차수, 카디널리티를 짚어 표시한 그림 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, diagram, table

HEAD = ("id", "name", "region", "email", "joined_on")
ROWS = [("1041", "언덕농원", "강원", "hill@customer.example", "2025-11-03"),
        ("1042", "민지네 농장", "전북", "minji@customer.example", "2026-01-15"),
        ("1043", "초록영농조합", "충남", "order@green-coop.example", "2026-02-02"),
        ("1044", "햇살농협", "경남", "buy@sunny-coop.example", "2026-02-20"),
        ("1045", "들꽃마을", "전북", "NULL", "2026-05-08"),
        ("1046", "바람골농장", "NULL", "wind@customer.example", "2026-08-30")]
WIDTHS = (8, 15, 9, 24, 13)
X0, TOP = 13, 31.0
RIGHT, BOTTOM = X0 + sum(WIDTHS), TOP - ROW_H * 7


def outline(d, x, y, w, h, color):
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor="none", edgecolor=color, lw=2.6, zorder=6))


def draw(d):
    P = d.P
    d.text(X0, TOP + 1.7, "member (릴레이션)", size=10.5, ha="left")
    ys = table(d, X0, TOP, None, HEAD, ROWS, WIDTHS, marks={(4, 3): "bg", (5, 2): "bg"})

    # 튜플: 1042번의 한 줄
    outline(d, X0, ys[1] - ROW_H / 2, sum(WIDTHS), ROW_H, P["accent"])
    d.text(0.8, ys[1], "튜플 (행)", size=10.5, color=P["accent"], ha="left")
    d.arrow(9.2, ys[1], X0 - 0.2, ys[1], lw=1.6)

    # 속성: region 한 줄
    rx, rw = X0 + WIDTHS[0] + WIDTHS[1], WIDTHS[2]
    outline(d, rx, BOTTOM, rw, TOP - BOTTOM, P["violet"])
    d.text(rx + rw / 2, TOP + 6.0, "속성 (컬럼)", size=10.5, color=P["violet"])
    d.arrow(rx + rw / 2, TOP + 4.6, rx + rw / 2, TOP + 0.2, color=P["violet"], lw=1.6)

    # 도메인: region에 들어올 수 있는 값
    bx, by, bw, bh = 54, TOP + 2.6, 41, 4.0
    d.box(bx, by, bw, bh, P["chip"], ec=P["orange"], lw=1.4)
    d.text(bx + bw / 2, by + bh / 2 - 0.1, "강원  경기  경남  경북  전남  전북  충남  충북  …", size=10)
    d.text(bx, by + bh + 1.7, "region의 도메인", size=10.5, color=P["orange"], ha="left")
    d.arrow(bx - 0.4, by + 1.6, rx + rw - 1.6, TOP + 0.3, color=P["orange"], lw=1.6)

    # 카디널리티와 차수
    def bracket(points):
        d.ax.plot(*zip(*points), color=P["dim"], lw=1.4, zorder=3, solid_joinstyle="miter")

    top_row, end = ys[0] + ROW_H / 2, RIGHT + 2.2
    bracket([(end - 1, top_row), (end, top_row), (end, BOTTOM), (end - 1, BOTTOM)])
    d.text(end + 1.2, (top_row + BOTTOM) / 2, "카디널리티 6", size=10.5, ha="left")
    low = BOTTOM - 1.9
    bracket([(X0, low + 1), (X0, low), (RIGHT, low), (RIGHT, low + 1)])
    d.text((X0 + RIGHT) / 2, low - 2.1, "차수 5", size=10.5)


diagram("05-member-parts", draw, w=10, h=4.1, xmax=100, ymax=41)
