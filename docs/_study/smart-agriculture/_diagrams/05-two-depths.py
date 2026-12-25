"""5장 5절: 얕은 센서와 깊은 센서의 두 주(예시 자료). 흙을 두 층의 물통으로 보고 한 시간씩 셈했다."""
import numpy as np

from _common import diagram

FC = 0.23                                     # 포장용수량
DEPTH = 250.0                                 # 한 층의 두께 [mm]. 0~25 cm와 25~50 cm
USE, SHARE = 5.0, 0.68                        # 하루에 쓰는 물 [mm]과 위층이 맡는 몫
DRAIN = 0.045                                 # 포장용수량을 넘은 물이 한 시간에 빠지는 몫
WATER = [(-14, 0, 60.0), (5 * 24 + 15, 5 * 24 + 16, 6.0), (9 * 24 + 5, 9 * 24 + 13, 28.0)]  # 시작, 끝 [시], 양 [mm]


def simulate():
    hours = np.arange(-24, 14 * 24 + 1)
    top, low = 0.145 * DEPTH, 0.165 * DEPTH
    out = []
    for h in hours:
        out.append((top / DEPTH * 100, low / DEPTH * 100))
        top += sum(mm / (b - a) for a, b, mm in WATER if a <= h < b)
        for_low = DRAIN * max(top - FC * DEPTH, 0)
        top -= for_low
        low += for_low
        low -= DRAIN * max(low - FC * DEPTH, 0)
        clock = h % 24                        # 해가 떠 있는 6시부터 19시까지만 마신다
        sip = USE * np.pi / 2 / 13 * np.sin(np.pi * (clock - 6) / 13) if 6 <= clock < 19 else 0
        top -= sip * SHARE
        low -= sip * (1 - SHARE)
    return hours / 24, np.array(out)


def draw(d):
    P = d.P
    day, theta = simulate()
    ax = d.fig.add_axes([0.075, 0.135, 0.825, 0.745])
    ax.set_facecolor(P["bg"])
    ax.axhline(23, color=P["dim"], lw=1.2, ls=(0, (4, 3)), zorder=1)
    ax.plot(day, theta[:, 0], color=P["accent"], lw=2.4, zorder=3)
    ax.plot(day, theta[:, 1], color=P["orange"], lw=2.4, zorder=3)
    ax.set_xlim(-1, 14)
    ax.set_ylim(12, 36)
    ax.set_xticks(range(0, 15, 2))
    ax.set_yticks([15, 20, 25, 30, 35])
    ax.tick_params(colors=P["dim"], labelsize=10.5, length=3)
    ax.set_xlabel("큰비가 그친 뒤 지난 날(일)", color=P["dim"], fontsize=11)
    ax.set_ylabel("토양 수분 함량(%)", color=P["dim"], fontsize=11)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(P["edge"])
    for x, label in ((-0.3, "큰비"), (5.65, "소나기"), (9.35, "물 대기")):
        ax.annotate(label, (x, 33.8), (x, 36.6), color=P["text"], fontsize=11, ha="center", va="bottom", annotation_clip=False,
                    arrowprops=dict(arrowstyle="-|>", color=P["dim"], lw=1.4))
    ax.annotate("이틀 뒤부터 천천히 내려간다", (2.0, 23.2), (3.0, 28.2), color=P["text"], fontsize=11, ha="left", va="center",
                arrowprops=dict(arrowstyle="-|>", color=P["dim"], lw=1.4))
    ax.text(7.6, 21.6, "깊은 센서(45 cm)", color=P["orange"], fontsize=11.5, ha="center", va="center")
    ax.text(6.2, 16.4, "얕은 센서(15 cm)", color=P["accent"], fontsize=11.5, ha="center", va="center")
    ax.text(14.2, 23.2, "포장용수량", color=P["dim"], fontsize=10, va="center")
    ax.text(13.9, 34.6, "예시 자료", color=P["dim"], fontsize=10, ha="right", va="center")


if __name__ == "__main__":
    diagram("05-two-depths", draw, w=11, h=4.9)
