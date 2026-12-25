"""9장 1절: 이상한 값의 네 가지 얼굴. 튐, 빠짐, 굳음, 서서히 틀어짐.

모두 예시 자료다. 위의 둘은 난방기가 8 °C를 지키는 겨울밤, 셋째는 볕이 드는 낮이다. 넷째는 이슬이 맺혀
100 %여야 하는 새벽마다 습도 센서가 가리킨 값으로, 네 해에 걸쳐 8 %p쯤 내려앉는다.
"""
import numpy as np

from _common import diagram


def draw(d):
    P = d.P
    rng = np.random.default_rng(3)
    left, right, top, low, w, h = 0.068, 0.568, 0.60, 0.115, 0.405, 0.335

    # 튐
    t = np.arange(0, 6.01, 1 / 6)
    night = 8.1 + 0.25 * np.sin(t * 5) + rng.normal(0, 0.08, len(t))
    ax = d.chart("", "온도(°C)", rect=(left, top, w, h), xlim=(0, 6), ylim=(0, 68), xticks=[0, 2, 4, 6], yticks=[0, 20, 40, 60])
    ax.set_xticklabels(["0시", "2시", "4시", "6시"])
    spike = night.copy(); spike[12] = 60
    ax.plot(t, spike, color=P["accent"], lw=2.2)
    ax.plot(t[11:14], spike[11:14], color=P["orange"], lw=2.4)
    ax.plot(t[12], 60, "o", ms=7, color=P["orange"])
    ax.text(2.18, 60, "60도 한 번", color=P["text"], fontsize=11, va="center")
    ax.text(5.95, 63, "튐", color=P["text"], fontsize=14, ha="right", va="center")

    # 빠짐
    ax = d.chart("", "", rect=(right, top, w, h), xlim=(0, 6), ylim=(4, 12.5), xticks=[0, 2, 4, 6], yticks=[4, 8, 12])
    ax.set_xticklabels(["0시", "2시", "4시", "6시"])
    gap = night.copy(); gap[(t > 1.6) & (t < 3.6)] = np.nan
    ax.plot(t, gap, color=P["accent"], lw=2.2)
    ax.annotate("", (3.62, 8.1), (1.52, 8.1), arrowprops=dict(arrowstyle="<->", color=P["orange"], lw=1.8))
    ax.text(2.57, 9.1, "값이 없다", color=P["text"], fontsize=11, ha="center", va="center")
    ax.text(5.95, 11.9, "빠짐", color=P["text"], fontsize=14, ha="right", va="center")

    # 굳음
    t = np.arange(6, 18.01, 1 / 6)
    real = 9 + 16 * np.clip(np.sin((t - 7.3) / 10.4 * np.pi), 0, None) ** 1.1
    ax = d.chart("", "온도(°C)", rect=(left, low, w, h), xlim=(6, 18), ylim=(5, 31), xticks=[6, 9, 12, 15, 18], yticks=[10, 20, 30])
    ax.set_xticklabels(["6시", "9시", "12시", "15시", "18시"])
    on = (t >= 10) & (t <= 16.01)
    shown = real.copy(); shown[on] = real[on][0]
    ax.plot(t, real, color=P["dim"], lw=1.4, ls=(0, (4, 3)))
    ax.plot(t, shown, color=P["accent"], lw=2.2)
    ax.plot(t[on], shown[on], color=P["orange"], lw=2.8)
    ax.text(13, 17.2, "여섯 시간 내내 같은 값", color=P["text"], fontsize=11, ha="center", va="center")
    ax.text(10.35, 26.2, "진짜 온도", color=P["dim"], fontsize=10.5, ha="right", va="center")
    ax.text(17.9, 29.2, "굳음", color=P["text"], fontsize=14, ha="right", va="center")

    # 서서히 틀어짐
    m = np.arange(0, 48.01, 0.5)
    ax = d.chart("", "습도(%)", rect=(right, low, w, h), xlim=(0, 48), ylim=(82, 104.5), xticks=[0, 12, 24, 36, 48], yticks=[85, 90, 95, 100])
    ax.set_xticklabels(["단 날", "1년", "2년", "3년", "4년"])
    ax.plot(m, np.full(len(m), 100.0), color=P["dim"], lw=1.4, ls=(0, (4, 3)))
    ax.plot(m, 99.2 - 8 / 48 * m + rng.normal(0, 0.4, len(m)), color=P["orange"], lw=2.2)
    ax.text(0.8, 101.8, "이슬 맺힌 새벽의 진짜 습도", color=P["dim"], fontsize=10.5, va="center")
    ax.text(19, 92.0, "센서가 가리킨 값", color=P["text"], fontsize=11, ha="center", va="center")
    ax.text(47.8, 102.9, "서서히 틀어짐", color=P["text"], fontsize=14, ha="right", va="center")
    ax.text(47.8, 83.4, "모두 예시 자료", color=P["dim"], fontsize=10, ha="right", va="center")


diagram("09-four-faces", draw, w=11.4, h=6.4)
