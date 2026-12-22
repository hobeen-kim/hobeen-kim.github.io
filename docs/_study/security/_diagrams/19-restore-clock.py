"""사고 하나를 사이에 두고 잃는 기록과 멈춘 시간을 잰다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    copy, hit, back = 9, 65, 88
    y, h = 7.4, 5.6
    for x1, x2, label, color, ec in ((copy, hit, "잃는 기록: 14시간 치", "brown", P["orange"]),
                                     (hit, back, "멈춘 시간:\n5시간 40분", "gray", None)):
        d.box(x1 + 0.3, y, x2 - x1 - 0.6, h, P[color], ec=ec, lw=2 if ec else 1.3, r=0.02)
        d.text((x1 + x2) / 2, y + h / 2, label, size=10.8)
    for x, t in ((copy, "새벽 3시\n마지막 사본"), (hit, "오후 5시\n사고"), (back, "밤 10시 40분\n밭 목록이 다시 보인다")):
        ax.plot([x, x], [y - 1.2, y + h + 1.4], color=P["edge"], lw=1.2, ls=(0, (4, 3)), zorder=0.5)
        d.text(x, y + h + 3.7, t, size=10.2)
    for x1, x2, t in ((copy, hit, "참을 수 있는 한도: RPO"), (hit, back, "참을 수 있는 한도: RTO")):
        d.arrow(x1 + 0.6, 4.6, x2 - 0.6, 4.6, style="<|-|>", lw=1.4)
        d.text((x1 + x2) / 2, 2.3, t, size=10.2)


diagram("19-restore-clock", draw, w=10.4, h=2.6, ymax=20)
