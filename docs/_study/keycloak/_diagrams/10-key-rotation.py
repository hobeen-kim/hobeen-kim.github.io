"""CH10 6절 평소의 키 교체와 급할 때의 키 교체 (light/dark PNG)."""
from _common import diagram

X0, X1 = 26.0, 98.0


def draw(d):
    P, ax = d.P, d.ax

    def bar(x1, x2, y, color, label, ec=None, ls=None, tc=None):
        d.box(x1, y, x2 - x1, 3.4, P[color], ec=P[ec] if ec else None, lw=1.3)
        d.text((x1 + x2) / 2, y + 1.7, label, size=9.4, color=P[tc] if tc else None)

    def mark(x, y1, y2, label, color="accent"):
        ax.plot([x, x], [y1, y2], color=P[color], lw=1.2, ls=(0, (3, 3)), zorder=1)
        d.text(x, y2 + 2.5, label, size=9.6, color=P[color])

    def rows(y, names):
        for i, n in enumerate(names):
            d.text(X0 - 1.6, y - i * 4.9 + 1.7, n, size=10, ha="right")

    names = ("옛 키", "새 키", "옛 키로 서명한\n토큰")

    # 평소
    y = 38.0
    d.text(1.5, y + 7.4, "평소", size=11.5, ha="left")
    rows(y, names)
    mark(42, y - 11.0, y + 4.9, "새 키를\n더한다")
    mark(58, y - 11.0, y + 4.9, "새 키로\n서명한다")
    mark(86, y - 11.0, y + 4.9, "옛 키를\n지운다")
    bar(X0, 58, y, "purple", "서명, 확인")
    bar(58, 86, y, "chip", "확인만 한다")
    bar(42, 58, y - 4.9, "chip", "목록에만 있다")
    bar(58, X1, y - 4.9, "purple", "서명, 확인")
    bar(X0, 73, y - 9.8, "green", "수명이 끝날 때까지 통한다")
    d.text(79.5, y - 8.1, "모두 끝났다", size=9.2, color=P["dim"])

    # 급할 때
    y = 13.0
    d.text(1.5, y + 7.4, "급할 때", size=11.5, ha="left")
    rows(y, names)
    mark(42, y - 11.0, y + 4.9, "새 키를 더하고\n옛 키를 끈다", "orange")
    bar(X0, 42, y, "purple", "서명, 확인")
    bar(42, X1, y - 4.9, "purple", "서명, 확인")
    bar(X0, 42, y - 9.8, "green", "통한다")
    bar(42, 68, y - 9.8, "bg", "API가 키를 다시 받으면 거절", ec="orange")


diagram("10-key-rotation", draw, w=11, h=4.9, ymax=49)
