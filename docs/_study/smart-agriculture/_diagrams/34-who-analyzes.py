"""34장 4절: 농장의 자료를 누가 분석하나. 온실 274곳과 논밭 124곳.

2025년 스마트농업 실태조사(농림축산식품부, 2026년 5월)의 표 2-22. 자료를 분석한다고 답한 곳에 물었다.
그 밖: 농정원, 도농업기술원, 기타를 더한 값.
"""
from _common import diagram

NAMES = ["농가가 직접", "지자체와 기술센터", "농촌진흥청", "장치를 단 업체", "그 밖"]
HOUSE = [67.5, 9.5, 6.2, 10.6, 6.2]
FIELD = [28.2, 44.4, 17.7, 6.5, 3.2]


def draw(d):
    P = d.P
    ax = d.chart("답한 곳 가운데(%)", "", rect=(0.178, 0.135, 0.802, 0.845), xlim=(0, 80), ylim=(-0.62, 4.62),
                 xticks=[0, 20, 40, 60, 80], yticks=[])
    for i, (name, a, b) in enumerate(zip(NAMES, HOUSE, FIELD)):
        y = 4 - i
        for v, dy, color in ((a, 0.19, "accent"), (b, -0.19, "orange")):
            ax.barh(y + dy, v, height=0.34, color=P[color], zorder=3)
            ax.text(v + 0.8, y + dy, f"{v}", fontsize=11, color=P["text"], ha="left", va="center", zorder=4)
        ax.text(-1, y, name, fontsize=11.5, color=P["text"], ha="right", va="center", clip_on=False)
    ax.text(58, 1.65, "온실 274곳", fontsize=12.5, color=P["accent"], ha="left", va="center")
    ax.text(58, 1.2, "논밭 124곳", fontsize=12.5, color=P["orange"], ha="left", va="center")


if __name__ == "__main__":
    print("합:", round(sum(HOUSE), 1), round(sum(FIELD), 1))
    diagram("34-who-analyzes", draw, w=9.4, h=4.5)
