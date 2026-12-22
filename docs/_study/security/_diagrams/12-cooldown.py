"""악성 판이 떠 있던 시간과 사흘 유예 (light/dark PNG). 앞의 셋은 실제 비율, xz는 화살표로 이어진다."""
from _common import diagram


def draw(d):
    P = d.P
    left, right = 27, 86
    unit = (right - left) / 72
    rows = (
        ("chalk와 debug", 2.0, "약 2시간"),
        ("axios", 2.9, "약 3시간"),
        ("TanStack", 4.6, "4시간 35분"),
        ("xz", None, "34일"),
    )
    h, step, top = 3.0, 5.0, 17.4
    for i, (name, hours, label) in enumerate(rows):
        y = top - i * step
        d.text(left - 2, y + h / 2, name, size=10.8, ha="right")
        if hours:
            d.box(left, y, hours * unit, h, P["brown"], ec=P["orange"], lw=1.6, r=0.01)
            d.text(left + hours * unit + 1.4, y + h / 2, label, size=10.4, ha="left")
        else:
            d.box(left, y, 66, h, P["brown"], ec=P["orange"], lw=1.6, r=0.01)
            d.arrow(left + 66.2, y + h / 2, 98.6, y + h / 2, color=P["orange"])
            d.text(left + 1.4, y + h / 2, label, size=10.4, ha="left")
    d.ax.plot([right, right], [1.2, 21.4], color=P["accent"], lw=2, zorder=6)
    d.text(right, 23.2, "사흘 뒤, 우리가 받기 시작한다", size=10.6)
    d.text(left, 23.2, "악성 판이 올라온 때", size=10.6)
    d.ax.plot([left, left], [1.2, 21.4], color=P["edge"], lw=1.2, ls=(0, (3, 3)), zorder=1)


diagram("12-cooldown", draw, w=10.2, h=2.7, ymax=25)
