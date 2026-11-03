"""24장: 샤드 라우터가 customer_id 범위로 요청을 샤드에 나눠 보낸다."""
from matplotlib.patches import Ellipse, Rectangle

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


def draw(d):
    P = d.P
    d.box(2, 16.5, 15, 8, P["gray"])
    d.text(9.5, 20.5, "클라이언트", size=10.5)
    d.arrow(17.2, 20.5, 26.8, 20.5)

    d.box(27, 16.5, 17, 8, P["blue"])
    d.text(35.5, 20.5, "샤드 라우터", size=10.5)

    shards = [("샤드 1", "customer_id 1 ~ 100만", 29.5),
              ("샤드 2", "customer_id 100만 + 1 ~ 200만", 16.0),
              ("샤드 3", "customer_id 200만 + 1 ~ 300만", 2.5)]
    for name, rng, y in shards:
        cylinder(d, 80, y + 0.5, 15, 9.5, P["green"], name, size=10.5)
        yc = y + 5.2
        d.arrow(44.2, 20.5, 79.6, yc, color=P["accent"])
        # 라벨은 화살표 위에 배경색 상자로 얹는다
        t = 0.55
        lx = 44.2 + (79.6 - 44.2) * t
        ly = 20.5 + (yc - 20.5) * t
        d.ax.text(lx, ly, rng, fontsize=9.5, color=P["dim"], ha="center", va="center",
                  zorder=6, bbox=dict(facecolor=P["bg"], edgecolor="none", pad=2.0))


diagram("24-shard-router", draw, w=12, h=5.2, ymax=43.33)
