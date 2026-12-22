"""CH06 6절 시크릿을 다시 만든 뒤 옛것과 새것이 통하는 기간 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    x0, xe, x1 = 24, 50, 88
    d.box(x0, 7.5, xe - x0, 20.5, P["chip"], ec=P["edge"], lw=0.8, r=0.01)
    d.text((x0 + xe) / 2, 25.3, "둘 다 통한다\n이 사이에 배포한다", size=9.8)
    d.box(8, 14.8, xe - 8, 5.6, P["gray"])
    d.text(16, 17.6, "옛 시크릿", size=10.6)
    d.box(x0, 8.4, x1 - x0, 5.6, P["green"])
    d.text(60, 11.2, "새 시크릿", size=10.6)
    d.arrow(4, 5.4, 97, 5.4, color=P["edge"], lw=1.4)
    for x, t in ((x0, "다시 만든 날"), (xe, "2일 뒤"), (x1, "90일 뒤")):
        d.ax.plot([x, x], [4.4, 6.4], color=P["edge"], lw=1.4)
        d.text(x, 2.4, t, size=10)
    d.text(xe + 1.5, 17.6, "옛 시크릿은 401", size=9.8, ha="left", color=P["orange"])
    d.arrow(x1, 21, x1, 14.6, color=P["orange"], lw=1.6)
    d.text(x1, 24.2, "그 전에 또 만들지\n않으면 새것도 401", size=9.8, color=P["orange"])


diagram("06-secret-rotation", draw, w=10.5, h=3.0, ymax=30)
