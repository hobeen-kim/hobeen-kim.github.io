"""37장 5절: 나쁜 해 하나가 흔드는 돈과 장치에 거는 돈의 크기.

쌀 1,044포대 x (57,735 - 46,175원) = 1,207만 원(2장), 딸기 매출 7,840만 원의 10% = 784만 원.
한꺼번에: 제어기 세 동 963만 + 자동조향 460만 원(35장). 둘째 해: 제어기 한 동 321만 + 계측기 여덟 240만 + 트랙터 하루 21만 원.
"""
from _common import diagram

RICE, BERRY = 522 * 40 / 20 * (57_735 - 46_175) / 1e4, 40_830_905 * 1.92 * 0.10 / 1e4
ROWS = [("쌀과 딸기 가격이\n함께 내린 해에 줄어드는 소득", RICE + BERRY, "orange"), ("제어기 세 동과 자동조향을\n한꺼번에 산다면", 963 + 460, "violet"),
        ("세 해 계획에서\n가장 많이 내는 둘째 해", 321 + 240 + 21, "accent"), ("한 동의 제어기가\n헛것이 된다면", 321, "accent")]


def draw(d):
    P = d.P
    ax = d.chart("만 원", "", rect=(0.255, 0.145, 0.725, 0.835), xlim=(0, 2260), ylim=(-0.55, 3.5),
                 xticks=[0, 500, 1000, 1500, 2000], yticks=[])
    for i, (name, won, color) in enumerate(ROWS):
        y = 3 - i
        ax.barh(y, won, height=0.54, color=P[color], zorder=3)
        ax.text(won + 24, y, f"{won:,.0f}만 원", fontsize=12, color=P["text"], va="center", zorder=5)
        ax.text(-30, y, name, fontsize=11.5, color=P["text"], ha="right", va="center", clip_on=False, linespacing=1.3)
    print([(n.replace("\n", " "), round(w)) for n, w, _ in ROWS], round(RICE), round(BERRY))


diagram("37-sizes", draw, w=10.2, h=4.3)
