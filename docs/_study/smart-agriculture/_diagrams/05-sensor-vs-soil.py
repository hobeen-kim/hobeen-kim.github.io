"""5장 6절: 흙의 실제 값과 공장 식으로 읽은 센서 값.

실제 값은 이기람 등 2022의 표 1, 센서의 출력값은 표 3이다. 출력값을 TEROS 12 설명서의 공장 식
(광물질 흙, 3.879e-4 x 출력 - 0.6956)에 넣어 셈했다.
"""
from _common import diagram, plt

# 이름, 위조점과 포장용수량의 실제 값 [%], 그때의 센서 출력값
SOILS = [
    ("안동 사과밭", (8.7, 17.0), (1964, 2090)),
    ("옥천 포도밭", (17.0, 33.2), (2007, 2498)),
    ("예산 배밭", (22.1, 30.4), (2166, 2451)),
]


def factory(out):
    return (3.879e-4 * out - 0.6956) * 100


def draw(d):
    P = d.P
    ax = d.fig.add_axes([0.235, 0.15, 0.735, 0.76])
    ax.set_facecolor(P["bg"])
    ax.set_xlim(0, 40)
    ax.set_ylim(-0.2, 9.3)
    for i, (name, real, out) in enumerate(SOILS):
        y = 6.6 - i * 3.1
        read = tuple(factory(o) for o in out)
        for (lo, hi), yy, color, who in ((real, y + 1.05, "green", "흙의 실제 값"), (read, y, "blue", "센서가 읽은 값")):
            ax.add_patch(plt.Rectangle((lo, yy), hi - lo, 0.82, facecolor=P[color], edgecolor=P["edge"], lw=1.3, zorder=3))
            ax.text(lo - 0.45, yy + 0.41, f"{lo:.1f}", color=P["text"], fontsize=10.5, ha="right", va="center")
            ax.text(hi + 0.45, yy + 0.41, f"{hi:.1f}", color=P["text"], fontsize=10.5, ha="left", va="center")
            ax.text(-0.7, yy + 0.41, who, color=P["dim"], fontsize=10.5, ha="right", va="center", clip_on=False)
        ax.text(-8.0, y + 0.93, name, color=P["text"], fontsize=12, ha="right", va="center", clip_on=False)
        for a, b in zip(real, read):
            ax.plot([a, b], [y + 1.05, y + 0.82], color=P["orange"], lw=1.6, zorder=4)
    ax.text(8.7, 9.0, "위조점", color=P["dim"], fontsize=10.5, ha="center", va="center")
    ax.text(17.0, 9.0, "포장용수량", color=P["dim"], fontsize=10.5, ha="center", va="center")
    ax.set_yticks([])
    ax.set_xticks([0, 10, 20, 30, 40])
    ax.tick_params(colors=P["dim"], labelsize=10.5, length=3)
    ax.set_xlabel("토양 수분 함량(%)", color=P["dim"], fontsize=11)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(P["edge"])


diagram("05-sensor-vs-soil", draw, w=10.2, h=4.9)
