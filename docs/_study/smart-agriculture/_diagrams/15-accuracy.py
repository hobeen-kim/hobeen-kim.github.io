"""15장 2절: 75마력 트랙터가 세 가지 땅에서 기준선을 벗어난 거리(원진호 등 2022).

땅마다 시속 2, 3, 4 km로 네 번씩, 열두 번 달렸다. 한 번 달린 평균이 가장 크게 치우친 값과 가장 크게 벗어난 순간을 나란히 둔다.
"""
from _common import diagram

ROWS = [("아스팔트", 2.44, 11.93), ("밭, 빈 차로", 7.32, 24.33), ("밭, 쟁기질하며", 11.34, 25.96)]
H = 0.36


def draw(d):
    P = d.P
    ax = d.chart("기준선에서 벗어난 거리(cm)", rect=(0.175, 0.145, 0.785, 0.83), xlim=(0, 30), ylim=(-0.62, 3.55),
                 xticks=range(0, 31, 5), yticks=[])
    y = 3.1
    ax.barh(y, 2.0, H, color=P["edge"], zorder=3)
    ax.text(2.0 + 0.35, y, "2.0", color=P["text"], fontsize=11, va="center")
    ax.text(-0.5, y, "안테나의 오차", color=P["text"], fontsize=11.5, ha="right", va="center", clip_on=False)
    for i, (name, mean, peak) in enumerate(ROWS):
        y = 2.0 - i
        ax.barh(y + H / 2, mean, H, color=P["accent"], zorder=3)
        ax.barh(y - H / 2, peak, H, color=P["orange"], zorder=3)
        ax.text(mean + 0.35, y + H / 2, f"{mean:.1f}", color=P["text"], fontsize=11, va="center")
        ax.text(peak + 0.35, y - H / 2, f"{peak:.1f}", color=P["text"], fontsize=11, va="center")
        ax.text(-0.5, y, name, color=P["text"], fontsize=11.5, ha="right", va="center", clip_on=False)
    ax.text(4.3, 2.0 + H / 2, "가장 나빴던 회의 평균", color=P["accent"], fontsize=11.5, va="center")
    ax.text(14.2, 2.0 - H / 2, "가장 크게 벗어난 순간", color=P["orange"], fontsize=11.5, va="center")


diagram("15-accuracy", draw, w=10.5, h=4.3)
