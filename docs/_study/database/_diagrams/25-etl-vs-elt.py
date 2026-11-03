"""25장: ETL과 ELT. 변환(T)이 DW 밖에서 일어나는가, DW 안에서 일어나는가."""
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
    d.text(x + 1.4, y + h - 2.0, label, size=9.5, color=P["dim"], ha="left")


def on_arrow(d, x1, y, x2, label):
    P = d.P
    d.arrow(x1, y, x2, y)
    d.ax.text((x1 + x2) / 2, y + 2.0, label, fontsize=9.2, color=P["dim"], ha="center",
              va="center", zorder=6)


def draw(d):
    P = d.P
    # ETL
    d.text(4.5, 33, "ETL", size=12, weight="bold")
    cylinder(d, 9, 28, 13, 10, P["blue"], "소스 DB")
    on_arrow(d, 22.3, 33, 31.7, "추출(E)")
    d.box(32, 28, 21, 10, P["brown"])
    d.text(42.5, 34.6, "ETL 서버·도구", size=10)
    d.text(42.5, 30.8, "변환(T)", size=10, weight="bold")
    on_arrow(d, 53.3, 33, 62.7, "적재(L)")
    group(d, 63, 25.5, 36, 15, "데이터 웨어하우스")
    d.box(70, 28, 22, 8.5, P["green"])
    d.text(81, 32.25, "정제된 테이블", size=10)

    d.ax.plot([1, 99], [21.5, 21.5], color=P["edge"], lw=0.8, linestyle=(0, (2, 3)))

    # ELT
    d.text(4.5, 10, "ELT", size=12, weight="bold")
    cylinder(d, 9, 5, 13, 10, P["blue"], "소스 DB")
    on_arrow(d, 22.3, 10, 31.7, "추출(E)·적재(L)")
    group(d, 32, 1.5, 67, 17, "데이터 웨어하우스")
    d.box(36, 5, 20, 8.5, P["gray"])
    d.text(46, 9.25, "원본 테이블", size=10)
    on_arrow(d, 56.3, 9.25, 69.7, "변환(T): SQL, dbt")
    d.box(70, 5, 22, 8.5, P["green"])
    d.text(81, 9.25, "정제된 테이블", size=10)


diagram("25-etl-vs-elt", draw, w=12, h=5.0, ymax=41.67)
