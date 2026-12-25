"""21장 2절: 여덟 구역을 차례로 돌 때 걸리는 시간. 한 번에 24 mm를 채우기와 밤마다 6 mm를 채우기."""
from _common import diagram

RATE = 1.0 / (0.2 * 0.7)             # 한 시간에 대는 깊이 [mm]
EFF, ZONES, NIGHT = 0.9, 8, 8        # 뿌리에 남는 몫, 구역의 수, 밤 9시부터 새벽 5시까지


def draw(d):
    P = d.P
    ax = d.chart("밤 9시에 시작한 뒤 지난 시간(시간)", "", rect=(0.115, 0.125, 0.86, 0.80), xlim=(0, 31.5), ylim=(-0.6, 18.6),
                 xticks=[0, 4, 8, 12, 16, 20, 24, 28], yticks=[])
    ax.axvspan(0, NIGHT, color=P["purple"], alpha=0.55, lw=0, zorder=0)
    ax.text(NIGHT / 2, 18.0, "밤 9시~새벽 5시", color=P["dim"], fontsize=10.5, ha="center", va="center")
    for base, depth, color, name in ((9.4, 24, "orange", "한 번에\n24 mm"), (0.4, 6, "accent", "밤마다\n6 mm")):
        span = depth / EFF / RATE
        for k in range(ZONES):
            y = base + (ZONES - 1 - k)
            ax.barh(y, span, left=k * span, height=0.74, color=P[color], zorder=3)
        ax.text(-0.45, base + 3.5, name, color=P[color], fontsize=12, ha="right", va="center", linespacing=1.35)
        end = ZONES * span
        ax.text(1.0 * span + 0.35, base + 7, "1구역", color=P["text"], fontsize=10, va="center")
        if depth == 24:
            ax.text((ZONES - 1) * span - 0.35, base, "8구역은 26시간 뒤에야 물을 받는다", color=P["text"], fontsize=11, ha="right", va="center")
            ax.text(end, base + 1.05, f"{end:.0f}시간", color=P["text"], fontsize=11.5, ha="right", va="center")
        else:
            ax.text(end + 0.35, base, f"7시간 반이면 8구역까지 끝난다", color=P["text"], fontsize=11, va="center")


diagram("21-rotation", draw, w=11, h=5.2)
print("한 구역 %.2f시간, %.2f시간 / 모두 %.1f시간, %.1f시간" % (24/EFF/RATE, 6/EFF/RATE, 8*24/EFF/RATE, 8*6/EFF/RATE))
