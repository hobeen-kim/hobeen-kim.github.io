"""6장 2절: 같은 공기를 세 가지로 재면.

수치는 Teichmann 등(Sensors 24(5):1564, 2024, CC BY 4.0)이 2023년 7월 27일 빈의 남향 흰 벽 앞에서 잰 하루 최고값이다.
기준은 그늘에서 팬으로 공기를 빨아들이며 잰 26.2도다.
"""
from matplotlib.patches import Ellipse

from _common import diagram, plt

BASE = 26.2
CASES = [("맨몸", 32.5), ("흰 접시를 겹친 가림통", 28.1), ("가림통에 팬까지", 27.1)]
WIDTH = 100 / 3


def draw(d):
    P, ax = d.P, d.ax

    def rect(x, y, w, h, color, z=4, ec="edge", lw=1.3):
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=P[color], edgecolor=P[ec], lw=lw, zorder=z))

    def sensor(x, y, h=8.6):
        rect(x - 0.9, y, 1.8, h, "blue", z=6, ec="accent", lw=1.6)

    def ray(x1, y1, x2, y2):
        d.arrow(x1, y1, x2, y2, color=P["orange"], lw=1.8)

    for i, (name, peak) in enumerate(CASES):
        x0 = i * WIDTH
        cx = x0 + WIDTH / 2
        d.text(cx, 57.5, name, size=13, weight="bold")

        if i == 0:                                              # 볕이 그대로 닿는다
            for k in (0, 1, 2):
                ray(cx - 11, 51.5 - k * 3.4, cx - 1.7, 44.6 - k * 3.4)
            ax.plot([cx, cx], [44.6, 50.5], color=P["edge"], lw=2, zorder=3)
            sensor(cx, 36)
            d.text(cx + 4.4, 40.3, "센서", size=10, color=P["dim"], ha="left")
        elif i == 1:                                            # 볕은 접시가 막지만 바람은 제 힘으로 들어와야 한다
            ax.plot([cx, cx], [47, 52.5], color=P["edge"], lw=2, zorder=3)
            for k in range(6):
                ax.add_patch(Ellipse((cx, 47 - k * 2.7), 13, 1.9, facecolor=P["chip"], edgecolor=P["edge"], lw=1.4, zorder=5))
            sensor(cx, 35.2, h=9.4)
            for k in (0, 1):
                ray(cx - 14, 53 - k * 4, cx - 7.0, 47.6 - k * 4)
            d.arrow(cx + 13.5, 40.2, cx + 7.6, 40.2, lw=1.6, ls="--")
            d.text(cx + 11.2, 36.6, "약한 바람", size=10, color=P["dim"])
        else:                                                   # 팬이 공기를 끌어온다
            rect(cx - 9.5, 38, 19, 7.4, "chip")
            ax.add_patch(plt.Rectangle((cx - 5.4, 40.8), 8.6, 1.8, facecolor=P["blue"], edgecolor=P["accent"], lw=1.6, zorder=6))
            rect(cx + 6.4, 38, 3.1, 7.4, "brown", z=6)
            for s in (-1, 1):
                ax.plot([cx + 7.0, cx + 8.9], [41.7 - s * 2.6, 41.7 + s * 2.6], color=P["text"], lw=1.6, zorder=7)
            d.arrow(cx - 15.5, 41.7, cx - 9.9, 41.7, lw=2.2)
            d.arrow(cx + 9.9, 41.7, cx + 15.3, 41.7, lw=2.2)
            d.text(cx + 8.0, 35.4, "팬", size=10, color=P["dim"])
            for k in (0, 1):
                ray(cx - 11 + k * 6, 54, cx - 6 + k * 6, 46.4)

        # 그날의 최고값. 기준선 위로 솟은 만큼이 볕이 만든 열이다
        scale = 2.75
        rect(cx - 5, 7.5, 10, (peak - BASE) * scale, "accent", ec="accent")
        d.text(cx, 7.5 + (peak - BASE) * scale + 2.0, f"{peak:.1f} °C", size=14, weight="bold")

    ax.plot([2, 98], [7.5, 7.5], color=P["dim"], lw=1.4, ls=(0, (5, 3)), zorder=3)
    d.text(2, 4.4, "그늘에서 바람을 쏘이며 잰 공기의 온도 26.2 °C", size=10.5, color=P["dim"], ha="left")


diagram("06-three-thermometers", draw, w=11, h=6.0, xmax=100, ymax=60)
