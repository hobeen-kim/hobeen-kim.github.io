"""25장: ETL 파이프라인. 소스 시스템 → Extract → Transform → Load → 데이터 웨어하우스."""
from matplotlib.patches import Ellipse, Rectangle, FancyBboxPatch

from _common import diagram


def cylinder(d, x, y, w, h, fc, label, size=10):
    P = d.P
    eh = h * 0.26
    d.ax.add_patch(Ellipse((x + w / 2, y + eh / 2), w, eh, facecolor=fc,
                           edgecolor=P["edge"], lw=1.3, zorder=2))
    d.ax.add_patch(Rectangle((x, y + eh / 2), w, h - eh, facecolor=fc,
                             edgecolor="none", zorder=2))
    d.ax.plot([x, x], [y + eh / 2, y + h - eh / 2], color=P["edge"], lw=1.3, zorder=3)
    d.ax.plot([x + w, x + w], [y + eh / 2, y + h - eh / 2], color=P["edge"], lw=1.3, zorder=3)
    d.ax.add_patch(Ellipse((x + w / 2, y + h - eh / 2), w, eh, facecolor=fc,
                           edgecolor=P["edge"], lw=1.3, zorder=3))
    d.text(x + w / 2, y + (h - eh) / 2, label, size=size)


def group(d, x, y, w, h, label):
    P = d.P
    d.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=1.2",
                                  linewidth=1.3, edgecolor=P["edge"], facecolor="none",
                                  linestyle=(0, (4, 3)), zorder=1))
    d.text(x + w / 2, y + h - 2.3, label, size=10.5, weight="bold")


def draw(d):
    P = d.P
    group(d, 1, 1, 20, 37, "소스 시스템")
    group(d, 26, 1, 46, 37, "ETL 프로세스")
    group(d, 77, 1, 22, 37, "데이터 웨어하우스")

    srcs = [("주문 DB", 24.5), ("고객 DB", 14.0), ("상품 DB", 3.5)]
    for label, y in srcs:
        cylinder(d, 4, y, 14, 8.5, P["blue"], label)

    steps = [("Extract", "데이터 추출", 28.5), ("Transform", "정제 · 통합 · 집계", 43), ("Load", "DW 적재", 57.5)]
    for title, sub, x in steps:
        d.box(x, 14, 12.5, 10, P["brown"])
        d.text(x + 6.25, 20.6, title, size=10.5, weight="bold")
        d.text(x + 6.25, 16.9, sub, size=8.8, color=P["dim"])
    d.arrow(41.2, 19, 42.8, 19)
    d.arrow(55.7, 19, 57.3, 19)

    for _, y in srcs:
        d.arrow(18.2, y + 4.0, 28.3, 19, color=P["accent"])

    d.box(80, 22.5, 16, 8, P["green"])
    d.text(88, 26.5, "팩트 테이블", size=10)
    d.box(80, 8.5, 16, 8, P["green"])
    d.text(88, 12.5, "디멘션 테이블", size=10)
    d.arrow(70.2, 20, 79.8, 26.5)
    d.arrow(70.2, 18, 79.8, 12.5)


diagram("25-etl-pipeline", draw, w=12, h=4.8, ymax=40.0)
