"""29장 3절: 속력마다 멈추는 데 드는 거리. 제동거리는 농업기계 검정기준 별표 2 제4호(자주식 기계)의 한계 0.15V + V^2/116이다."""
from _common import diagram

SPEEDS = [(3.5, "앞들 논의 로터리"), (10, "큰 밭의 밭갈이"), (20, "큰 밭의 약 뿌리기")]
THINK, ASK = 0.5, 4.0                              # 기계가 알아채고 정하는 시간, 사람에게 묻고 기다리는 시간 [초] (가정)


def draw(d):
    P = d.P
    ax = d.chart("알아챈 자리에서 멈출 때까지 가는 거리(m)", "", rect=(0.185, 0.15, 0.79, 0.74), xlim=(0, 35.5), ylim=(-0.62, 2.56),
                 xticks=range(0, 36, 5), yticks=[])
    for i, (v, what) in enumerate(SPEEDS):
        y, m = 2 - i, v / 3.6
        parts = [(THINK * m, P["accent"]), (0.15 * v, P["orange"]), (v * v / 116, P["violet"])]
        left = 0
        for length, color in parts:
            ax.barh(y, length, left=left, height=0.5, color=color, zorder=3)
            left += length
        ax.barh(y, ASK * m, left=left, height=0.5, facecolor="none", edgecolor=P["dim"], lw=1.3, ls=(0, (4, 3)), zorder=2)
        ax.text(0, y + 0.40, f"{left:.1f} m", color=P["text"], fontsize=12, ha="left", va="center", fontweight="bold")
        ax.text(left + ASK * m + 0.35, y, f"{left + ASK * m:.1f} m", color=P["dim"], fontsize=11.5, va="center")
        ax.text(-0.5, y + 0.14, f"시속 {v:g} km", color=P["text"], fontsize=12, ha="right", va="center", clip_on=False)
        ax.text(-0.5, y - 0.18, what, color=P["dim"], fontsize=10, ha="right", va="center", clip_on=False)
        print(v, [round(p[0], 2) for p in parts], round(left, 2), round(left + ASK * m, 2))
    ax.text(9.6 + 10.8, 0, "사람에게 묻고 4초를 기다리면", color=P["dim"], fontsize=10.5, ha="center", va="center")
    for x, label, color in ((1.39, "알아채고\n정하기", "accent"), (4.28, "브레이크가\n듣기까지", "orange"), (7.5, "줄어들며\n가기", "violet")):
        ax.text(x, -0.45, label, color=P[color], fontsize=10, ha="center", va="center", linespacing=1.15)


diagram("29-stopping", draw, w=11, h=4.7)
