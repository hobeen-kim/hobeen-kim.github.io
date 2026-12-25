"""19장 4절: 살포기의 문이 다 바뀌는 데 4초가 걸릴 때, 경계에서 뿌리는 양(예시 자료).

시속 8 km면 4초에 8.9 m를 간다. 앞당기지 않으면 경계를 넘은 다음에야 바뀌기 시작하고, 절반만큼 앞당기면 틀리는 자리가
경계의 양쪽으로 나뉜다. 바뀌는 모양은 S자 곡선으로 지어냈다.
"""
import numpy as np

from _common import diagram

SPEED, SECONDS = 8 / 3.6, 4                      # m/s, 초
OUT, IN = 2.6, 1.0                               # 경계 밖과 안의 목표 [질소 kg/10a]


def gate(x, start):
    t = np.clip((x - start) / (SPEED * SECONDS), 0, 1)
    return OUT + (IN - OUT) * (3 * t ** 2 - 2 * t ** 3)


def draw(d):
    P = d.P
    x = np.linspace(-14, 18, 1200)
    want = np.where(x < 0, OUT, IN)
    late, early = gate(x, 0), gate(x, -SPEED * SECONDS / 2)
    ax = d.chart("경계에서부터 간 거리(m)", "뿌리는 양(질소 kg/10a)", rect=(0.085, 0.16, 0.895, 0.79), xlim=(-14, 18), ylim=(0, 3.3),
                 xticks=[-10, -5, 0, 5, 10, 15], yticks=[0, 1, 2, 3])
    ax.fill_between(x, want, late, where=late > want + 1e-6, color=P["orange"], alpha=0.22, lw=0, zorder=1)
    ax.plot(x, want, color=P["dim"], lw=1.8, ls=(0, (4, 3)), zorder=3)
    ax.plot(x, late, color=P["orange"], lw=2.8, zorder=4)
    ax.plot(x, early, color=P["accent"], lw=2.8, zorder=4)
    ax.text(5.6, 2.25, "앞당기지 않으면", fontsize=12, color=P["orange"], ha="left", va="center")
    ax.text(-3.6, 1.72, "2초 앞당기면", fontsize=12, color=P["accent"], ha="right", va="center")
    ax.text(12.6, 1.17, "처방 지도의 목표", fontsize=11, color=P["dim"], ha="left", va="center")
    ax.annotate("", (SPEED * SECONDS, 0.55), (0, 0.55), arrowprops=dict(arrowstyle="<|-|>", color=P["text"], lw=1.4), zorder=5)
    ax.text(SPEED * SECONDS / 2, 0.36, "8.9 m", fontsize=11.5, color=P["text"], ha="center", va="center")
    ax.text(-13.6, 0.16, "예시 자료", fontsize=10.5, color=P["dim"], ha="left", va="center")


if __name__ == "__main__":
    diagram("19-late-gate", draw, w=10, h=4.2)
