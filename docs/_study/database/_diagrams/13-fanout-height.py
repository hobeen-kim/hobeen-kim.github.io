"""13장: 팬아웃이 크면 트리가 낮다 (B+Tree 3단계 vs 이진 탐색 트리 28단계)."""
from _common import diagram
from matplotlib.lines import Line2D
from matplotlib.patches import Circle


def line(d, x1, y1, x2, y2, color=None, lw=1.0):
    d.ax.add_line(Line2D([x1, x2], [y1, y2], color=color or d.P["edge"], lw=lw, zorder=2))


def draw(d):
    P = d.P
    # ---------- B+Tree ----------
    d.text(38, 55.5, "B+Tree (팬아웃 약 900)", size=11.5, weight="bold")
    # 루트
    d.box(33, 44, 10, 5.5, P["blue"], ec=P["accent"], lw=1.8)
    d.text(38, 46.75, "루트", size=9.5, weight="bold")
    d.text(46, 46.75, "1페이지", size=9, color=P["dim"], ha="left")
    # 브랜치
    bx = [6, 16, 26, 36, 46]
    for x in bx:
        d.box(x, 30, 8, 5, P["blue"], lw=1.0)
        line(d, 38, 44, x + 4, 35)
    d.text(58, 32.5, "…", size=14, color=P["dim"])
    d.box(62, 30, 8, 5, P["blue"], lw=1.0)
    line(d, 38, 44, 66, 35)
    d.text(38, 39.3, "", size=1)
    d.text(73, 32.5, "브랜치", size=9.5, weight="bold", ha="left")
    d.text(73, 29.3, "최대 928페이지", size=9, color=P["dim"], ha="left")
    # 리프
    for i in range(12):
        x = 2 + i * 4.6
        d.box(x, 15, 3.6, 5, P["green"], lw=0.8)
    for i in range(3):
        line(d, 10, 30, 3.8 + i * 4.6, 20)
    d.text(59.5, 17.5, "…", size=14, color=P["dim"])
    d.box(63.5, 15, 3.6, 5, P["green"], lw=0.8)
    d.text(73, 18.0, "리프", size=9.5, weight="bold", ha="left")
    d.text(73, 14.8, "최대 928 × 928 = 861,184페이지", size=9, color=P["dim"], ha="left")
    d.text(38, 7.5, "행: 861,184 × 약 234 ≈ 2억 개", size=10.5, weight="bold", color=P["accent"])
    d.text(38, 3.3, "어떤 행이든 페이지 3개만 읽으면 찾는다", size=9.5, color=P["dim"])

    # ---------- 이진 탐색 트리 ----------
    d.text(107, 55.5, "이진 탐색 트리 (팬아웃 2)", size=11.5, weight="bold")
    pts = [(107, 49), (101, 44), (105, 39), (99, 34)]
    pts2 = [(103, 22), (97, 17), (101, 12)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        line(d, x1, y1, x2, y2)
    for (x1, y1), (x2, y2) in zip(pts2, pts2[1:]):
        line(d, x1, y1, x2, y2)
    for x, y in pts + pts2:
        d.ax.add_patch(Circle((x, y), 1.6, facecolor=P["purple"], edgecolor=P["edge"], lw=1.0,
                              zorder=3))
    d.text(101, 28, "⋮", size=16, color=P["dim"])
    d.text(110, 34, "2억 개면", size=9.5, ha="left", weight="bold")
    d.text(110, 30.5, "28단계", size=11, ha="left", weight="bold", color=P["orange"])
    d.text(103, 3.3, "단계마다 다른 페이지일 수 있다", size=9.5, color=P["dim"])


diagram("13-fanout-height", draw, w=12, h=5.9, xmax=120, ymax=59)
