"""13장 4절: 같은 수신기가 얼마 뒤에 같은 자리로 돌아왔을 때 두 값이 얼마나 어긋나는가.

자료와 셈은 13-cep-95.py와 같다(대전의 열두 날, 34,500번). 같은 날 안에서 일정한 시간을 사이에 둔 두 값의 수평 거리를 모두
모았고, "다른 달"은 서로 다른 날의 값을 무작위로 9만 9천 쌍 짝지었다.
"""
from _common import diagram

GAPS = ["2분", "5분", "15분", "1시간", "3시간", "12시간", "다른 달"]
HALF = [0.07, 0.13, 0.29, 0.79, 0.97, 1.24, 1.16]
P95 = [0.38, 0.57, 1.06, 2.45, 2.62, 3.40, 3.41]


def draw(d):
    P = d.P
    x = range(len(GAPS))
    ax = d.chart("다시 돌아올 때까지 걸린 시간", "먼젓번 값과 어긋난 거리(m)", rect=(0.075, 0.15, 0.76, 0.81), xlim=(-0.5, 6.25), ylim=(0, 3.8),
                 yticks=[0, 1, 2, 3], grid=True)
    ax.set_xticks(list(x), GAPS)
    ax.axvspan(-0.5, 2.0, color=P["blue"], alpha=0.55, lw=0, zorder=0)
    for y, color, label in ((P95, "orange", "백 번에 아흔다섯 번은\n이 안에 든다"), (HALF, "accent", "절반은 이 안에 든다")):
        ax.plot(x, y, color=P[color], lw=2.6, marker="o", ms=6.5, zorder=4)
        ax.text(6.18, y[-1], label, color=P[color], fontsize=11.5, ha="left", va="center", clip_on=False, linespacing=1.3)
        for i, dx, dy, ha in ((0, -0.09 if y is HALF else 0, 0.02 if y is HALF else 0.24, "right" if y is HALF else "center"),
                              (2, -0.08, 0.2, "right"), (6, 0, 0.24, "center")):
            ax.text(i + dx, y[i] + dy, f"{y[i]:.1f} m" if y[i] >= 1 else f"{y[i] * 100:.0f} cm", color=P["text"], fontsize=10.5, ha=ha, va="center", zorder=5)
    ax.text(0.75, 3.45, "옆 줄로 돌아오는 동안", color=P["text"], fontsize=11.5, ha="center", va="center")


diagram("13-come-back", draw, w=10.6, h=4.9)
