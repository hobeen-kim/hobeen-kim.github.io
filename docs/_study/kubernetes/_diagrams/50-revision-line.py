"""50장 4절: 스냅샷 뒤로 나아간 번호, 옵션 없이 되살린 번호, 번호를 올려 되살린 번호를 견준 그림 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    snap, seen = 32, 56

    def line(y, name, x0, x1, color, ls="-"):
        d.text(12, y, name, size=10.5)
        d.arrow(x0, y, x1, y, color=color, ls=ls, lw=2.4)

    d.ax.plot([snap, snap], [2, 27.5], color=P["dim"], lw=1.1, ls=(0, (4, 3)), zorder=1)
    d.ax.plot([seen, seen], [2, 27.5], color=P["dim"], lw=1.1, ls=(0, (4, 3)), zorder=1)
    d.text(snap, 30, "스냅샷\n142342", size=10)
    d.text(seen, 30, "컨트롤러가 본 끝\n142420", size=10)

    line(23, "되살리기 전", 24, 62, P["accent"])
    line(14, "옵션 없이", snap, 49, P["orange"])
    d.text(50.5, 14, "142345", size=10, color=P["orange"], ha="left")
    line(5, "번호를 올려서", 84, 96, P["accent"])
    d.ax.plot([snap, 82], [5, 5], color=P["dim"], lw=1.4, ls=":", zorder=1)
    d.text(84, 8.6, "1000142342", size=10)


diagram("50-revision-line", draw, w=11, h=3.7, ymax=33)
