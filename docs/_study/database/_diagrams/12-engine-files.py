"""12장: InnoDB와 MyISAM이 같은 users 테이블을 파일에 담는 방식."""
from _common import diagram
from matplotlib.lines import Line2D


def chip(d, x, y, w, h, s, fc=None, size=8.3, ec=None, lw=1.0):
    d.box(x, y, w, h, fc or d.P["chip"], ec=ec, lw=lw)
    d.text(x + w / 2, y + h / 2, s, size=size)


def line(d, x1, y1, x2, y2):
    d.ax.add_line(Line2D([x1, x2], [y1, y2], color=d.P["edge"], lw=1.1, zorder=3))


def draw(d):
    P = d.P
    # ---------- InnoDB ----------
    d.text(30, 51.5, "InnoDB", size=12.5, weight="bold")
    d.box(2, 1.5, 56, 46, P["blue"], alpha=0.6)
    d.text(30, 44.5, "users.ibd: 데이터와 인덱스가 한 파일", size=9.5, weight="bold")

    d.text(30, 39.5, "클러스터드 인덱스 = 테이블 (PK 순서)", size=9, color=P["dim"])
    chip(d, 25, 31, 10, 4.5, "루트", fc=P["blue"])
    leaves = [(5, "id 1 · 행 전체"), (22, "id 2 · 행 전체"), (39, "id 3 · 행 전체")]
    for x, s in leaves:
        chip(d, x, 21, 16, 5.5, s, fc=P["green"])
        line(d, 30, 31, x + 8, 26.5)

    d.text(30, 4.3, "세컨더리 인덱스 idx_email (email 순서)", size=9, color=P["dim"])
    sec = [(5, "a@x · id 2", 30), (22, "b@x · id 3", 47), (39, "c@x · id 1", 13)]
    for x, s, target in sec:
        chip(d, x, 7.5, 16, 5.5, s)
        d.arrow(x + 8, 13.3, target, 20.6, color=P["accent"], lw=1.2)

    # ---------- MyISAM ----------
    d.text(90, 51.5, "MyISAM", size=12.5, weight="bold")
    d.box(62, 26, 56, 21.5, P["brown"], alpha=0.6)
    d.text(90, 44.5, "users.MYD: 데이터 (넣은 순서대로)", size=9.5, weight="bold")
    rows = [(65, "주소 0 · id 3 행"), (82.5, "주소 1 · id 1 행"), (100, "주소 2 · id 2 행")]
    for x, s in rows:
        chip(d, x, 30, 16, 6.5, s, fc=P["brown"])

    d.box(62, 1.5, 56, 21.5, P["gray"], alpha=0.9)
    d.text(90, 4.3, "users.MYI: 인덱스 (키 → 행 주소)", size=9.5, weight="bold")
    idx = [(65, "id 1 → 주소 1", 90.5), (82.5, "id 2 → 주소 2", 108), (100, "id 3 → 주소 0", 73)]
    for x, s, target in idx:
        chip(d, x, 9, 16, 5.5, s)
        d.arrow(x + 8, 14.8, target, 29.6, color=P["orange"], lw=1.2)


diagram("12-engine-files", draw, w=12, h=5.4, xmax=120, ymax=54)
