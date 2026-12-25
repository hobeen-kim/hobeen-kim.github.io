"""1장 2절: 논물 보기 하나를 네 가지로 하는 농장. 세 걸음 가운데 어디를 기계가 맡느냐가 다르다."""
from _common import diagram, plt

STEPS = [("재기", 32), ("정하기", 59.5), ("움직이기", 87)]
# 농장의 모습, (재기, 정하기, 움직이기)의 (맡은 쪽, 색). 색이 None이면 그 걸음이 없다
ROWS = [
    ("지금의 민지", ("눈과 장화", "gray"), ("민지", "gray"), ("손", "gray")),
    ("물 높이를\n재는 센서", ("센서", "blue"), ("민지", "gray"), ("손", "gray")),
    ("시각이 되면\n열리는 물꼬", ("재지 않는다", None), ("미리 정한 시각", "gray"), ("모터", "brown")),
    ("높이를 보고\n열리는 물꼬", ("센서", "blue"), ("제어기", "purple"), ("모터", "brown")),
]
BW, BH, GAP = 18, 6.2, 9.3


def draw(d):
    P, ax = d.P, d.ax
    for name, x in STEPS:
        d.text(x, 45.6, name, size=13.5, weight="bold")
    d.arrow(STEPS[0][1] + 5, 45.6, STEPS[1][1] - 6, 45.6, color=P["dim"], lw=1.4)
    d.arrow(STEPS[1][1] + 6, 45.6, STEPS[2][1] - 7, 45.6, color=P["dim"], lw=1.4)
    d.path([(STEPS[2][1], 48.2), (STEPS[2][1], 51.2), (STEPS[0][1], 51.2), (STEPS[0][1], 48.0)], color=P["dim"], lw=1.4)
    d.text(STEPS[1][1], 53.2, "움직인 다음에는 다시 잰다", size=10.5, color=P["dim"])

    for i, (farm, *cells) in enumerate(ROWS):
        y = 37 - i * GAP
        d.text(18, y, farm, size=11.5, ha="right")
        for k, ((label, color), (_, x)) in enumerate(zip(cells, STEPS)):
            if color:
                d.box(x - BW / 2, y - BH / 2, BW, BH, P[color])
                d.text(x, y, label, size=11.5)
            else:
                ax.add_patch(plt.Rectangle((x - BW / 2, y - BH / 2), BW, BH, facecolor="none", edgecolor=P["orange"], lw=1.4, ls=(0, (4, 3)), zorder=2))
                d.text(x, y, label, size=11.5, color=P["orange"])
            if k < 2 and color:
                d.arrow(x + BW / 2 + 0.6, y, STEPS[k + 1][1] - BW / 2 - 0.6, y, lw=1.6)

    d.box(23.2, 0.9, 3, 2.2, P["gray"])
    d.text(27.8, 2, "사람이 맡은 걸음", size=10, color=P["dim"], ha="left")
    for x, color in ((50.7, "blue"), (54.3, "purple"), (57.9, "brown")):
        d.box(x, 0.9, 3, 2.2, P[color])
    d.text(62.5, 2, "기계가 맡은 걸음", size=10, color=P["dim"], ha="left")


diagram("01-three-steps", draw, w=10.6, h=5.9, xmax=100, ymax=55)
