"""24장: 클라이언트가 쿼리 라우터를 거쳐 여러 노드에 접근하는 분산 데이터베이스."""
from matplotlib.patches import Ellipse, Rectangle, FancyBboxPatch

from _common import diagram


def cylinder(d, x, y, w, h, fc, label, size=10.5):
    P = d.P
    eh = h * 0.24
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
    d.text(x + 1.5, y + h - 2.2, label, size=9.5, color=P["dim"], ha="left")


def draw(d):
    P = d.P
    # 분산 DB 경계
    group(d, 34, 1.5, 64.5, 40, "분산 데이터베이스 (사용자에게는 DB 한 대처럼 보인다)")

    d.box(2, 16, 17, 9, P["gray"])
    d.text(10.5, 20.5, "클라이언트", size=11)

    d.box(38.5, 16, 18, 9, P["blue"])
    d.text(47.5, 20.5, "쿼리 라우터", size=11)

    d.arrow(19.2, 20.5, 38.3, 20.5)
    d.text(26.5, 23.2, "단일 DB처럼 접근", size=9.5, color=P["dim"])

    nodes = [("노드 1\n서울", 28.5), ("노드 2\n부산", 15.5), ("노드 3\n제주", 2.5)]
    for label, y in nodes:
        cylinder(d, 73, y + 1, 19, 10, P["green"], label, size=10)
        d.arrow(56.7, 20.5, 72.8, y + 5.6, color=P["accent"])


diagram("24-distributed-overview", draw, w=12, h=5.2, ymax=43.33)
