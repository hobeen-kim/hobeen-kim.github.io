"""13장: 세컨더리 인덱스로 찾은 뒤 PK로 클러스터드 인덱스를 다시 찾는 과정 (InnoDB)."""
from _common import diagram
from matplotlib.lines import Line2D


def line(d, x1, y1, x2, y2, color=None, lw=1.1):
    d.ax.add_line(Line2D([x1, x2], [y1, y2], color=color or d.P["edge"], lw=lw, zorder=2))


def draw(d):
    P = d.P
    A, O = P["accent"], P["orange"]
    # 질의
    d.box(2, 47, 34, 6, P["purple"])
    d.text(19, 50, "WHERE email = 'b@x.com'", size=9.8, weight="bold")

    # ---------- 세컨더리 인덱스 ----------
    d.box(2, 3, 50, 39, P["gray"], alpha=0.8)
    d.text(27, 5.2, "논클러스터드 인덱스 (세컨더리 인덱스 idx_email)", size=9.6, weight="bold")
    d.box(20, 27, 14, 6, P["blue"], ec=A, lw=2)
    d.text(27, 30, "루트", size=9.5, weight="bold")
    d.box(4, 10, 22, 11, P["chip"])
    d.text(15, 17.6, "리프: email=a@x.com", size=8.6)
    d.text(15, 13.6, "PK=5", size=9.5, weight="bold")
    d.box(28, 10, 22, 11, P["chip"], ec=A, lw=2.2)
    d.text(39, 17.6, "리프: email=b@x.com", size=8.6)
    d.text(39, 13.6, "PK=12", size=9.5, weight="bold", color=A)
    line(d, 23, 27, 15, 21)
    line(d, 31, 27, 39, 21, color=A, lw=2.4)
    d.arrow(19, 46.7, 25, 33.3, color=A, lw=2)
    d.text(16.5, 39.5, "①", size=11, color=A, weight="bold")

    # ---------- 클러스터드 인덱스 ----------
    d.box(66, 3, 52, 39, P["blue"], alpha=0.55)
    d.text(92, 5.2, "클러스터드 인덱스 (테이블 데이터)", size=9.6, weight="bold")
    d.box(85, 27, 14, 6, P["blue"], ec=O, lw=2)
    d.text(92, 30, "루트", size=9.5, weight="bold")
    d.box(68, 10, 23, 11, P["green"])
    d.text(79.5, 17.6, "PK=5", size=9.5, weight="bold")
    d.text(79.5, 13.6, "name=Alice, ...", size=8.6)
    d.box(93, 10, 23, 11, P["green"], ec=O, lw=2.2)
    d.text(104.5, 17.6, "PK=12", size=9.5, weight="bold", color=O)
    d.text(104.5, 13.6, "name=Bob, ...", size=8.6)
    line(d, 88, 27, 79.5, 21)
    line(d, 96, 27, 104.5, 21, color=O, lw=2.4)

    # PK로 재탐색
    d.arrow(50.3, 16, 84.7, 30, color=O, lw=2.2, rad=-0.25)
    d.text(59, 30.5, "② PK로 재탐색", size=10, color=O, weight="bold")


diagram("13-secondary-lookup", draw, w=12, h=5.5, xmax=120, ymax=55)
