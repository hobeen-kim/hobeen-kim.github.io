"""24장: 복제, 파티셔닝, 샤딩이 데이터를 어떻게 두는지 비교."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def group(d, x, y, w, h, label):
    P = d.P
    d.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=1.2",
                                  linewidth=1.3, edgecolor=P["edge"], facecolor="none",
                                  linestyle=(0, (4, 3)), zorder=1))
    d.text(x + w / 2, y + h - 2.4, label, size=11, weight="bold")


def server(d, x, y, w, h, title, rows, cw=4.2, gap=0.8):
    """DB 서버 상자 안에 행(A~D) 칩을 그린다."""
    P = d.P
    d.box(x, y, w, h, P["gray"])
    d.text(x + w / 2, y + h - 2.2, title, size=9.5)
    total = len(rows) * cw + (len(rows) - 1) * gap
    cx = x + (w - total) / 2
    for r in rows:
        fc = P["blue"] if r in "AB" else P["green"]
        d.box(cx, y + 1.5, cw, 4.2, fc, lw=1.0)
        d.text(cx + cw / 2, y + 3.6, r, size=10)
        cx += cw + gap


def draw(d):
    P = d.P
    # 1. 복제
    group(d, 1, 1, 31, 45, "복제")
    server(d, 5.5, 29, 22, 9.5, "프라이머리 (쓰기)", "ABCD")
    server(d, 2, 11, 14, 9.5, "레플리카 1", "ABCD", cw=2.7, gap=0.5)
    server(d, 17, 11, 14, 9.5, "레플리카 2", "ABCD", cw=2.7, gap=0.5)
    d.arrow(13, 28.8, 9, 20.7)
    d.arrow(20, 28.8, 24, 20.7)
    d.text(16.5, 24.6, "복사", size=9, color=P["dim"])
    d.text(16.5, 5.5, "같은 데이터를 여러 벌", size=10, color=P["dim"])

    # 2. 파티셔닝
    group(d, 34.5, 1, 31, 45, "파티셔닝")
    d.box(37.5, 11, 25, 27.5, P["gray"])
    d.text(50, 35.8, "DB 서버 1대", size=9.5)
    d.text(50, 32.3, "orders 테이블", size=9, color=P["dim"])
    for i, (label, rows) in enumerate((("파티션 p1", "AB"), ("파티션 p2", "CD"))):
        x = 39.5 + i * 11.5
        d.box(x, 14, 10, 14.5, P["chip"], lw=1.0)
        d.text(x + 5, 25.9, label, size=9)
        for j, r in enumerate(rows):
            fc = P["blue"] if r in "AB" else P["green"]
            d.box(x + 2.9, 15.5 + (1 - j) * 4.8, 4.2, 4.0, fc, lw=1.0)
            d.text(x + 5, 17.5 + (1 - j) * 4.8, r, size=10)
    d.text(50, 5.5, "한 서버 안에서 조각낸다", size=10, color=P["dim"])

    # 3. 샤딩
    group(d, 68, 1, 31, 45, "샤딩")
    d.box(75.5, 30, 16, 7, P["blue"])
    d.text(83.5, 33.5, "샤드 라우터", size=9.5)
    server(d, 69.5, 11, 13, 9.5, "샤드 1", "AB")
    server(d, 84.5, 11, 13, 9.5, "샤드 2", "CD")
    d.arrow(80, 29.8, 76.5, 20.7)
    d.arrow(87, 29.8, 90.5, 20.7)
    d.text(83.5, 5.5, "다른 데이터를 여러 서버에", size=10, color=P["dim"])


diagram("24-replication-vs-sharding", draw, w=13, h=6.2, ymax=47.69)
