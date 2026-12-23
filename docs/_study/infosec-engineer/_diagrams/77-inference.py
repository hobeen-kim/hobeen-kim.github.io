"""CH77 2절 통계 질의 둘의 차이로 한 농장의 값이 드러나는 모습 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 38
FARMS = [("민지네", "딸기"), ("푸른들", "감자"), ("냇가밭", "배추"),
         ("솔숲농원", "감자"), ("바람골", "배추"), ("언덕밭", "고추")]
W, GAP, X0 = 14.2, 2.0, 2.4


def bracket(d, x1, x2, y, tick, color):
    d.ax.plot([x1, x1, x2, x2], [y + tick, y, y, y + tick], color=color, lw=1.8, zorder=3,
              solid_joinstyle="miter")


def draw(d):
    P = d.P
    left = [X0 + i * (W + GAP) for i in range(len(FARMS))]
    for i, ((name, crop), x) in enumerate(zip(FARMS, left)):
        hot = i == 0
        d.box(x, 15.0, W, 8.0, P["green"] if hot else P["chip"], ec=P["orange"] if hot else None,
              lw=2.6 if hot else 1.2)
        d.text(x + W / 2, 20.6, name, size=SIZE, weight="bold" if hot else "normal")
        d.text(x + W / 2, 17.3, crop, size=SIZE - 1)

    bracket(d, left[0], left[-1] + W, 26.0, -1.6, P["accent"])
    d.text((left[0] + left[-1] + W) / 2, 29.4, "첫 질의: 강릉", size=SIZE)
    d.text((left[0] + left[-1] + W) / 2, 33.4, "여섯 농장, 4,830,000원", size=SIZE + 0.5, weight="bold")

    bracket(d, left[1], left[-1] + W, 12.0, 1.6, P["accent"])
    d.text((left[1] + left[-1] + W) / 2, 8.6, "둘째 질의: 강릉에서 딸기 농장은 빼고", size=SIZE)
    d.text((left[1] + left[-1] + W) / 2, 4.6, "다섯 농장, 3,580,000원", size=SIZE + 0.5, weight="bold")

    d.arrow(left[0] + W / 2, 14.6, left[0] + W / 2, 8.6, color=P["orange"])
    d.text(left[0] + W / 2, 5.9, "1,250,000원", size=SIZE + 0.5, weight="bold", color=P["orange"])


diagram("77-inference", draw, w=10, h=YMAX * 0.1, ymax=YMAX)
