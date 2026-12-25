"""8장 5절: 끊긴 밤의 온도를 도착한 때로 그린 것과 잰 때로 그린 것.

온도는 23장 4절의 모형(켜고 끄기, 폭 0.2 °C)으로 셈한 예시 자료다. 바깥은 -7 °C로 두고, 밤 10시에
8.03 °C로 식어 가던 때에서 시작해 02:30부터 03:20까지 난방을 끊었다. 도착한 때는 mosquitto 2.0.21과
paho-mqtt 2.1.0으로 10분을 0.5초로 줄여 흉내 낸 실행의 기록이다. 02:30에 길이 끊기고 03:37에 이어졌다.
"""
import numpy as np

from _common import diagram

TEMP = [8.0, 8.2, 8.2, 7.8, 7.9, 8.1, 8.3, 8.0, 7.8, 8.0, 8.2, 8.1, 7.9, 8.1, 8.3, 8.0, 7.3, 6.6, 5.9,
        5.3, 4.8, 6.0, 7.2, 8.4, 7.9, 7.9, 8.1, 8.3, 8.0, 7.8, 8.0, 8.2, 8.1, 7.7, 7.9, 8.1, 8.2]      # 0시부터 10분마다
CUT, BACK = 150, 217                                      # 끊긴 때와 이어진 때 [0시부터 지난 분]
AGAIN = [(218.1, 15)]                                     # 두 번 온 값: (도착한 때, 몇 번째 칸)
LATE = {i: 220.1 for i in range(16, 22)}                  # 디스크에 있다가 한꺼번에 도착한 값


def draw(d):
    P = d.P
    took = np.arange(len(TEMP)) * 10
    came = sorted([(LATE.get(i, t), v) for i, (t, v) in enumerate(zip(took, TEMP))] + [(t, TEMP[i]) for t, i in AGAIN])
    ticks = [0, 60, 120, 180, 240, 300, 360]
    panels = ((0.575, came, "orange", "도착한 때로 그리면"), (0.115, list(zip(took, TEMP)), "accent", "잰 때로 그리면"))
    for bottom, points, color, title in panels:
        ax = d.chart("", "온도(°C)", rect=(0.075, bottom, 0.90, 0.36), xlim=(-4, 364), ylim=(4, 9), xticks=ticks, yticks=[4, 6, 8])
        ax.set_xticklabels([f"{t // 60}시" for t in ticks])
        ax.axvspan(CUT, BACK, color=P["gray"], zorder=0)
        x, y = zip(*points)
        if color == "orange":                             # 빈 구간은 잇지 않는다
            k = [i for i, t in enumerate(x) if t <= CUT + 1]
            ax.plot(x[:len(k)], y[:len(k)], color=P[color], lw=1.6, zorder=3)
            ax.plot(x[len(k):], y[len(k):], color=P[color], lw=1.6, zorder=3)
        else:
            ax.plot(x, y, color=P[color], lw=1.6, zorder=3)
        ax.plot(x, y, "o", ms=5, color=P[color], zorder=4)
        ax.text(4, 4.75, title, fontsize=12, color=P[color], ha="left", va="center")
        ax.text((CUT + BACK) / 2, 8.75, "길이 끊긴 동안", fontsize=10.5, color=P["dim"], ha="center", va="center")
        if color == "accent":
            ax.text(204, 4.72, "3시 20분, 4.8 °C", fontsize=11, color=P["text"], ha="left", va="center")
        else:
            ax.text(226, 5.4, "여덟 개가 한꺼번에", fontsize=11, color=P["text"], ha="left", va="center")
            ax.text(357, 4.75, "예시 자료", fontsize=10.5, color=P["dim"], ha="right", va="center")


diagram("08-late-values", draw, w=11, h=5.4)
