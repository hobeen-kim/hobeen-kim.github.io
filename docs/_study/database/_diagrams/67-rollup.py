"""67장 2절: ROLLUP이 내는 아홉 행. 분기와 종류의 여섯 행이 분기의 소계 둘로, 다시 총계 하나로 접힌다."""
from _common import diagram

LEAF = [("모종", "936,000"), ("비료", "99,000"), ("도구", "6,000"), ("모종", "735,000"), ("비료", "217,500"), ("도구", "3,000")]


def draw(d):
    P = d.P
    w, gap, x0 = 11.6, 1.6, 19

    def node(cx, y, bw, top, amount, ec=None):
        d.box(cx - bw / 2, y, bw, 6.6, P["blue"], ec=ec, lw=2.0 if ec else 1.4)
        d.text(cx, y + 4.6, top, size=10)
        d.text(cx, y + 1.9, amount, size=10.5)

    xs = [x0 + w / 2 + i * (w + gap) + (2.4 if i >= 3 else 0) for i in range(6)]
    subs = [sum(xs[:3]) / 3, sum(xs[3:]) / 3]
    mid = sum(subs) / 2
    for i, (kind, amount) in enumerate(LEAF):
        node(xs[i], 2, w, kind, amount)
        d.arrow(xs[i], 8.9, subs[i // 3] + (i % 3 - 1) * 4.2, 14.6, color=P["edge"], lw=1.3)
    for cx, name, amount in zip(subs, ("3분기", "4분기"), ("1,041,000", "955,500")):
        node(cx, 15, 15, name, amount, ec=P["accent"])
        d.arrow(cx, 21.9, mid + (3.4 if cx > mid else -3.4), 27.6, color=P["edge"], lw=1.3)
    node(mid, 28, 17, "모두", "1,996,500", ec=P["accent"])
    for y, s in ((5.3, "(분기, 종류)"), (18.3, "(분기)"), (31.3, "( )")):
        d.text(9, y, s, size=10.5, color=P["dim"])


diagram("67-rollup", draw, w=10, h=3.7, xmax=101, ymax=36.6)
