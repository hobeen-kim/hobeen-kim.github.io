"""10장 1절: 잎 한 장에 닿은 빛 100이 가는 곳. 잎 모형 PROSPECT-D(prosail 2.0.5)로 셈한 값.

엽록소 45 ug/cm2, 층의 수 1.5, 카로티노이드 8, 물 0.015 cm, 마른 물질 0.008 g/cm2.
"""
from _common import diagram, plt

# 이름, 되돌림, 통과, 먹음 [%]
LIGHT = [
    ("파랑(490 nm)", 4.3, 0.8, 94.8),
    ("초록(560 nm)", 12.9, 12.7, 74.5),
    ("빨강(665 nm)", 3.7, 0.7, 95.7),
    ("근적외선(850 nm)", 44.6, 47.8, 7.6),
]


def draw(d):
    P = d.P
    ax = d.chart(rect=(0.17, 0.02, 0.81, 0.96), xlim=(0, 100.6), ylim=(-0.62, 3.8), xticks=[], yticks=[])
    ax.spines["bottom"].set_visible(False)
    for i, (name, back, through, eaten) in enumerate(LIGHT):
        y, x = 3 - i, 0
        for value, color in ((back, "green"), (through, "blue"), (eaten, "gray")):
            ax.add_patch(plt.Rectangle((x, y), value, 0.68, facecolor=P[color], edgecolor=P["edge"], lw=1.2, zorder=3))
            if value > 3:
                ax.text(x + value / 2, y + 0.34, f"{value:.0f}", color=P["text"], fontsize=12, ha="center", va="center", zorder=4)
            x += value
        ax.text(-1.2, y + 0.34, name, color=P["text"], fontsize=11.5, ha="right", va="center", clip_on=False)
    for x, label in ((22.3, "되돌려 보낸다"), (68.5, "뒤로 통과시킨다"), (96.2, "먹는다")):
        ax.text(x, -0.26, label, color=P["dim"], fontsize=11.5, ha="center", va="center")


diagram("10-leaf-light", draw, w=10.6, h=3.9)
