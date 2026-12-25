"""21장 5절: 하룻밤의 유량(예시 자료). 여덟 구역을 56분씩 돌다가 4구역은 막히고 6구역에서 관이 터진다."""
import numpy as np

from _common import diagram

GOOD, EACH = 13.4, 56 / 60           # 한 구역이 열렸을 때의 유량 [톤/시간], 한 구역에 트는 시간
LEVEL = [13.5, 13.3, 13.4, 11.6, 13.4]


def flow():
    rng = np.random.default_rng(20)
    t, q = [0.0], [0.0]
    for k, level in enumerate(LEVEL):
        a = k * EACH
        x = np.linspace(a + 0.05, a + EACH - 0.03, 18)
        t += [a + 0.01, *x, a + EACH - 0.01]
        q += [level * 0.72, *(level + rng.normal(0, 0.07, len(x))), level * 0.8]
    a = 5 * EACH
    x = np.linspace(a + 0.05, a + 0.42, 9)
    burst = np.linspace(a + 0.44, a + 0.56, 5)
    t += [a + 0.01, *x, *burst, a + 0.58, 7.6]
    q += [GOOD * 0.72, *(GOOD + rng.normal(0, 0.07, len(x))), *(17.2 + rng.normal(0, 0.1, len(burst))), 0, 0]
    return t, q


def draw(d):
    P = d.P
    ax = d.chart("", "유량(시간당 톤)", rect=(0.075, 0.095, 0.895, 0.845), xlim=(0, 7.6), ylim=(0, 20.5),
                 xticks=[0, 1, 2, 3, 4, 5, 6, 7], yticks=[0, 5, 10, 15, 20])
    ax.set_xticklabels(["밤 9시", "10시", "11시", "자정", "새벽 1시", "2시", "3시", "4시"])
    ax.axhspan(GOOD * 0.95, GOOD * 1.05, color=P["accent"], alpha=0.16, lw=0, zorder=0)
    t, q = flow()
    ax.plot(t, q, color=P["accent"], lw=2.2, zorder=3)
    for k in range(6):
        ax.text((k + 0.5) * EACH if k < 5 else 5 * EACH + 0.27, 3.4, f"{k + 1}구역", color=P["dim"], fontsize=10.5, ha="center", va="center")
    ax.text(5.95, GOOD, "셈한 13.4톤의 위아래 5 %", color=P["accent"], fontsize=10.5, ha="left", va="center")
    ax.annotate("4구역만 적다: 막힘", (3.5 * EACH, 11.4), (3.5 * EACH, 7.2), color=P["text"], fontsize=11, ha="center", va="center",
                arrowprops=dict(arrowstyle="-|>", color=P["orange"], lw=1.8))
    ax.annotate("갑자기 는다: 터진 관", (5 * EACH + 0.44, 17.2), (3.55, 18.6), color=P["text"], fontsize=11, ha="center", va="center",
                arrowprops=dict(arrowstyle="-|>", color=P["orange"], lw=1.8))
    ax.annotate("제어기가 펌프를 멈춘다", (5 * EACH + 0.62, 1.0), (6.35, 3.6), color=P["text"], fontsize=11, ha="center", va="center",
                arrowprops=dict(arrowstyle="-|>", color=P["dim"], lw=1.4))
    ax.text(7.55, 19.6, "예시 자료", color=P["dim"], fontsize=10, ha="right", va="center")


diagram("21-flow-night", draw, w=11, h=4.9)
