"""CH30 1절 마이너마다 고쳐 주는 기간 (light/dark PNG)."""
from datetime import date

from _common import diagram

START, END = date(2026, 4, 1), date(2027, 12, 31)


def x(d):
    return 6 + (d - START).days / (END - START).days * 90


def draw(d):
    P = d.P
    axis = 5.2
    d.ax.plot([6, 97], [axis, axis], color=P["edge"], lw=1.2)
    for y, m in ((2026, 4), (2026, 7), (2026, 10), (2027, 1), (2027, 4), (2027, 7), (2027, 10)):
        t = x(date(y, m, 1))
        d.ax.plot([t, t], [axis - 0.6, axis + 0.6], color=P["edge"], lw=1.2)
        d.text(t, 2.8, f"{y}.{m}", size=9.2, color=P["dim"])

    bars = [
        ("26.6", date(2026, 4, 8), date(2026, 7, 9), 26.5, "gray", None),
        ("26.7", date(2026, 7, 9), date(2026, 10, 1), 20.5, "gray", None),
        ("26.8", date(2026, 10, 1), date(2027, 9, 30), 14.5, "purple", None),
        ("27.0부터 (예정)", date(2027, 3, 31), date(2027, 12, 31), 8.5, "chip", "accent"),
    ]
    for label, a, b, y, color, ec in bars:
        d.box(x(a) + 0.2, y, x(b) - x(a) - 0.4, 4.4, P[color], ec=P[ec] if ec else None)
        d.text((x(a) + x(b)) / 2, y + 2.2, label, size=10.6)

    hit = x(date(2026, 11, 18))
    d.ax.plot([hit, hit], [axis, 33.2], color=P["orange"], lw=1.6, ls=(0, (4, 3)), zorder=6)
    d.text(hit + 1, 32, "2026년 11월 18일, Java 결함 공지", size=10, color=P["orange"], ha="left")


diagram("30-support-window", draw, w=11, h=3.9, ymax=35)
