"""울릴 만한 일의 세 모양: 없어야 하는 일, 처음 보는 일, 너무 많은 일 (light/dark PNG). 모양을 보이려고 지어낸 값이다."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    w, h, y0 = 27, 12.0, 4.6

    def panel(x0, title):
        d.text(x0 + w / 2, y0 + h + 2.4, title, size=11.8, weight="bold")
        ax.plot([x0, x0 + w], [y0, y0], color=P["edge"], lw=1.2)
        d.text(x0 + w / 2, y0 - 2.0, "시간", size=9.6, color=P["dim"])

    # 없어야 하는 일: 평소에는 아무것도 없다
    x0 = 3.5
    panel(x0, "없어야 하는 일")
    ax.scatter([x0 + 19.5], [y0 + 6.6], s=130, color=P["orange"], linewidths=0, zorder=3)
    d.text(x0 + 19.5, y0 + 10.0, "한 번이면\n울린다", size=9.8)

    # 처음 보는 일: 늘 같은 줄에 있던 점이 다른 줄에 찍힌다
    x0 = 36.5
    panel(x0, "처음 보는 일")
    base, new = y0 + 3.4, y0 + 9.4
    ax.plot([x0 + 1, x0 + w - 1], [base, base], color=P["accent"], lw=0.9, ls=":", zorder=1)
    ax.scatter([x0 + 2.4 + i * 2.75 for i in range(9)], [base] * 9, s=46, color=P["accent"], linewidths=0, zorder=3)
    ax.scatter([x0 + 20.3], [new], s=130, color=P["orange"], linewidths=0, zorder=3)
    d.text(x0 + 9.2, base + 2.6, "늘 쓰이던 곳", size=9.8)
    d.text(x0 + 13.2, new, "다른 곳", size=9.8)

    # 너무 많은 일: 막대 하나가 문턱을 넘는다
    x0 = 69.5
    panel(x0, "너무 많은 일")
    limit = y0 + 6.8
    for i, v in enumerate((2.6, 3.4, 2.2, 4.0, 3.0, 2.4, 10.8, 3.2)):
        hot = y0 + v > limit
        ax.bar(x0 + 2.4 + i * 3.1, v, width=2.1, bottom=y0, color=P["orange" if hot else "accent"], zorder=3)
    ax.plot([x0 + 0.4, x0 + w], [limit, limit], color=P["dim"], lw=1.3, ls=(0, (4, 3)), zorder=2)
    d.text(x0 + 4.2, limit + 1.7, "문턱", size=9.8)


diagram("27-three-shapes", draw, w=11, h=2.4, ymax=21.8)
