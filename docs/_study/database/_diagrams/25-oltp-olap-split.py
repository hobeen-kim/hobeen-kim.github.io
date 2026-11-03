"""25장: 운영 DB(OLTP)와 데이터 웨어하우스(OLAP)를 나누고 ETL/CDC로 잇는 구조."""
from matplotlib.patches import Ellipse, Rectangle, FancyBboxPatch

from _common import diagram


def cylinder(d, x, y, w, h, fc, label, size=10.5):
    P = d.P
    eh = h * 0.22
    d.ax.add_patch(Ellipse((x + w / 2, y + eh / 2), w, eh, facecolor=fc,
                           edgecolor=P["edge"], lw=1.4, zorder=2))
    d.ax.add_patch(Rectangle((x, y + eh / 2), w, h - eh, facecolor=fc,
                             edgecolor="none", zorder=2))
    d.ax.plot([x, x], [y + eh / 2, y + h - eh / 2], color=P["edge"], lw=1.4, zorder=3)
    d.ax.plot([x + w, x + w], [y + eh / 2, y + h - eh / 2], color=P["edge"], lw=1.4, zorder=3)
    d.ax.add_patch(Ellipse((x + w / 2, y + h - eh / 2), w, eh, facecolor=fc,
                           edgecolor=P["edge"], lw=1.4, zorder=3))
    d.text(x + w / 2, y + (h - eh) / 2, label, size=size)


def group(d, x, y, w, h, label):
    P = d.P
    d.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=1.2",
                                  linewidth=1.3, edgecolor=P["edge"], facecolor="none",
                                  linestyle=(0, (4, 3)), zorder=1))
    d.text(x + 1.5, y + h - 2.3, label, size=10, color=P["dim"], ha="left")


def draw(d):
    P = d.P
    group(d, 1, 4.5, 43, 29, "운영 영역")
    group(d, 56, 4.5, 43, 29, "분석 영역")

    d.box(3.5, 14, 13, 9, P["gray"])
    d.text(10, 18.5, "사용자\n(웹, 앱)", size=10)
    d.arrow(16.7, 18.5, 24.3, 18.5)
    d.text(20.5, 23.5, "짧은\n트랜잭션\n다수", size=8.8, color=P["dim"])
    cylinder(d, 24.5, 10, 17, 17, P["blue"], "운영 DB\n(OLTP)\n\n주문·결제·회원", size=10)

    d.arrow(41.8, 18.5, 58.3, 18.5, lw=2.2)
    d.ax.text(50, 18.5, "ETL 또는 CDC", fontsize=9.5, color=P["dim"], ha="center", va="center",
              zorder=6, bbox=dict(facecolor=P["bg"], edgecolor="none", pad=2.0))
    d.text(50, 14.0, "주기적으로\n또는 변경분만", size=8.8, color=P["dim"])

    cylinder(d, 58.5, 10, 18, 17, P["green"], "데이터\n웨어하우스\n(OLAP)\n수년 치 이력", size=10)
    d.arrow(83.3, 18.5, 76.7, 18.5)
    d.text(80, 23.5, "큰 집계\n쿼리\n소수", size=8.8, color=P["dim"])
    d.box(83.5, 14, 13.5, 9, P["gray"])
    d.text(90.25, 18.5, "분석가,\nBI 대시보드", size=10)


diagram("25-oltp-olap-split", draw, w=12, h=4.5, ymax=37.5)
