"""키가 필요한 기간과 키가 통하는 기간의 틈 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    left, done, leak, right = 18, 48, 78, 98
    h = 5.0
    rows = (
        (12.4, "키가\n필요한 기간", ((left, done, "green", "외주로 일한다", False),)),
        (3.4, "키가\n통하는 기간", ((left, done, "green", "외주로 일한다", False),
                                     (done, leak, "brown", "쓰는 사람이 없다", False),
                                     (leak, right, "brown", "공격자가 쓴다", True))),
    )
    for y, name, spans in rows:
        d.text(8.5, y + h / 2, name, size=10.4)
        for x1, x2, color, label, hot in spans:
            d.box(x1 + 0.25, y, x2 - x1 - 0.5, h, P[color], ec=P["orange"] if hot else None, lw=2 if hot else 1.1, r=0.02)
            d.text((x1 + x2) / 2, y + h / 2, label, size=10.4)
    for x, t in ((done, "외주가 끝난 날"), (leak, "업체가 뚫린 날")):
        d.ax.plot([x, x], [1.8, 19.4], color=P["edge"], lw=1.1, ls=(0, (4, 3)), zorder=0.5)
        d.text(x, 21.2, t, size=10.2)


diagram("08-leftover-key", draw, w=10.2, h=2.5, ymax=23.5)
