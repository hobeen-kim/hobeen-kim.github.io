"""1장 1절: 파일 방식(프로그램마다 자기 파일, 주소가 세 곳에) vs 데이터베이스 방식(DBMS를 거쳐 한 곳)."""
from matplotlib.patches import Ellipse, Rectangle

from _common import diagram


def cylinder(d, x, y, w, h, fc, ec):
    """x, y = 왼쪽 아래. 윗면 타원이 있는 원통."""
    ax = d.ax
    eh = h * 0.16
    ax.add_patch(Ellipse((x + w / 2, y + eh / 2), w, eh, facecolor=fc, edgecolor=ec, lw=1.4, zorder=0.4))
    ax.add_patch(Rectangle((x, y + eh / 2), w, h - eh, facecolor=fc, edgecolor="none", zorder=0.5))
    ax.plot([x, x], [y + eh / 2, y + h - eh / 2], color=ec, lw=1.4, zorder=0.6)
    ax.plot([x + w, x + w], [y + eh / 2, y + h - eh / 2], color=ec, lw=1.4, zorder=0.6)
    ax.add_patch(Ellipse((x + w / 2, y + h - eh / 2), w, eh, facecolor=fc, edgecolor=ec, lw=1.4, zorder=0.7))


def draw(d):
    P = d.P
    # 두 그룹 틀
    for gx in (1, 52):
        d.box(gx, 1, 47, 48, P["gray"], ec=P["edge"], lw=1.0)
        d.ax.patches[-1].set_zorder(0.1)
    d.text(3, 46, "파일 방식", size=12, weight="bold", ha="left")
    d.text(54, 46, "데이터베이스 방식", size=12, weight="bold", ha="left")

    # 왼쪽: 프로그램마다 자기 파일
    progs = ["주문 프로그램", "배송 프로그램", "고객 관리\n프로그램"]
    files = [
        ("주문목록.xlsx", "주문번호, 상품", "주소: 마포구", False),
        ("배송목록.xlsx", "주문번호, 받는 사람", "주소: 마포구\n(옛 주소)", True),
        ("고객목록.xlsx", "이름, 전화번호", "주소: 성동구\n(새 주소)", False),
    ]
    xs = [3.5, 18.5, 33.5]
    for x, pname, (fname, c1, c2, bad) in zip(xs, progs, files):
        d.box(x, 34, 12.5, 7.5, P["blue"])
        d.text(x + 6.25, 37.75, pname, size=9.5)
        d.arrow(x + 6.25, 34, x + 6.25, 29.6, color=P["accent"])
        d.box(x, 6, 12.5, 23, P["brown"])
        d.text(x + 6.25, 26.2, fname, size=9.2, weight="bold")
        d.box(x + 0.9, 17.5, 10.7, 5.6, P["chip"], lw=1.0)
        d.text(x + 6.25, 20.3, c1, size=8.4)
        ec = P["orange"]
        d.box(x + 0.9, 8.0, 10.7, 7.6, P["chip"], ec=ec, lw=2.0 if bad else 1.4)
        d.text(x + 6.25, 11.8, c2, size=8.4, color=P["orange"] if bad else P["text"],
               weight="bold" if bad else "normal")
    d.ax.plot([9.75, 39.75], [4.2, 4.2], color=P["orange"], lw=1.4, ls="--", zorder=2)
    for x in (9.75, 24.75, 39.75):
        d.ax.plot([x, x], [4.2, 8.0], color=P["orange"], lw=1.4, ls="--", zorder=2)
    d.text(24.75, 2.6, "같은 고객 주소가 세 곳에", size=9, color=P["orange"])

    # 오른쪽: 모든 프로그램이 DBMS를 거쳐 한 데이터베이스로
    xs2 = [54.5, 69.5, 84.5]
    for x, pname in zip(xs2, progs):
        d.box(x, 34, 12.5, 7.5, P["blue"])
        d.text(x + 6.25, 37.75, pname, size=9.5)
        d.arrow(x + 6.25, 34, 75.5 + (x - 69.5) * 0.35, 27.3, color=P["accent"])
    d.box(58, 20.5, 35, 6.8, P["purple"], ec=P["violet"], lw=1.6)
    d.text(75.5, 23.9, "DBMS (MySQL, PostgreSQL 등)", size=10, weight="bold")
    d.arrow(75.5, 20.5, 75.5, 16.6, color=P["accent"])
    cylinder(d, 61, 3, 29, 13.6, P["green"], P["edge"])
    d.text(75.5, 12.4, "데이터베이스", size=10.5, weight="bold")
    d.box(64.5, 5.2, 22, 4.6, P["chip"], ec=P["orange"], lw=1.4)
    d.text(75.5, 7.5, "고객 주소는 한 곳: 성동구", size=8.8)


diagram("01-file-vs-db", draw, w=13, h=6.5, xmax=100, ymax=50)
