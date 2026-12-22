"""사람이 쓸 때와 번호를 훑을 때, 연 회원번호가 그리는 모양 (light/dark PNG). 모양을 보이려고 지어낸 값이다."""
import random

from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    rnd = random.Random(9)

    def panel(x0, title, points, color, size):
        w, h, y0 = 42, 20, 4.2
        d.text(x0 + w / 2, y0 + h + 2.2, title, size=11.5, weight="bold")
        ax.plot([x0, x0], [y0, y0 + h], color=P["edge"], lw=1.2)
        ax.plot([x0, x0 + w], [y0, y0], color=P["edge"], lw=1.2)
        d.text(x0 + w / 2, y0 - 2.2, "시간", size=10, color=P["dim"])
        ax.text(x0 - 1.8, y0 + h / 2, "연 회원번호", fontsize=10, color=P["dim"], rotation=90, ha="center", va="center")
        xs = [x0 + 1 + px * (w - 2) for px, _ in points]
        ys = [y0 + 0.8 + py * (h - 1.6) for _, py in points]
        ax.scatter(xs, ys, s=size, color=P[color], linewidths=0, zorder=3)

    normal = [(rnd.random(), rnd.random()) for _ in range(34)]
    scan = [(i / 240, i / 240) for i in range(241)]
    panel(5.5, "운영 담당이 문의를 처리할 때", normal, "accent", 26)
    panel(55.5, "번호를 차례로 훑을 때", scan, "orange", 14)


diagram("09-scan-pattern", draw, w=10, h=3.0, ymax=30)
