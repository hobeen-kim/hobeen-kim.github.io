"""CH27 4절 두 쪽을 읽는 사이에 한 명이 지워지면 한 명을 건너뛰는 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    w, gap = 11.6, 1.2
    x0 = 15.5

    def row(y, names, title, lit=None, skipped=None):
        d.text(1.2, y + 3.4, title, size=10.4, ha="left")
        for i, name in enumerate(names):
            x = x0 + i * (w + gap)
            fc = P["blue"] if lit and i in lit else P["chip"]
            ec = P["orange"] if skipped == i else None
            d.box(x, y, w, 6.8, fc, ec=ec, lw=2.4 if skipped == i else 1.4)
            d.text(x + w / 2, y + 3.4, name, size=9.8)

    edge = x0 + 4 * (w + gap) - gap / 2
    d.ax.plot([edge, edge], [3, 33.5], color=P["accent"], lw=1.6, ls=(0, (5, 4)), zorder=1)
    d.text(edge - 1.5, 35.4, "첫 쪽 (0~99번째)", size=9.8, color=P["dim"], ha="right")
    d.text(edge + 1.5, 35.4, "둘째 쪽 (100번째부터)", size=9.8, color=P["dim"], ha="left")
    row(23, ["…", "worker095", "worker096", "worker097", "worker098", "worker099"], "첫 쪽을\n읽을 때", lit={0, 1, 2, 3})
    row(7, ["…", "worker096", "worker097", "worker098", "worker099", "worker100"], "둘째 쪽을\n읽을 때", lit={4, 5}, skipped=3)
    d.text(x0 + (4 * (w + gap)) / 2 - gap / 2, 18.4, "worker010이 지워져 한 칸씩 당겨진다", size=9.8, color=P["dim"])
    d.text(x0 + 3 * (w + gap) + w / 2, 3.4, "한 번도 읽지 않았다", size=9.8, color=P["orange"])


diagram("27-page-shift", draw, w=10, h=3.8, ymax=38)
