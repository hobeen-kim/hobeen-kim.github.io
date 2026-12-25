"""26장 1절: 소 21마리를 100일 지켜본 2,100칸. 진짜 알림 90, 헛알림 100, 놓친 발정 10.

발정은 소마다 21일에 한 번 온다. 21마리의 시작 날을 하루씩 어긋나게 두면 100일에 꼭 100번이 된다.
"""
import random

from _common import diagram

COWS, DAYS, CYCLE = 21, 100, 21
rng = random.Random(26)
starts = list(range(CYCLE))
rng.shuffle(starts)
heat = [(d, c) for c in range(COWS) for d in range(DAYS) if (d - starts[c]) % CYCLE == 0]
calm = [(d, c) for c in range(COWS) for d in range(DAYS) if (d - starts[c]) % CYCLE != 0]
missed = set(rng.sample(heat, round(len(heat) * 0.10)))
false = rng.sample(calm, round(len(calm) * 0.05))
hits = [p for p in heat if p not in missed]
print(f"발정 {len(heat)}, 아닌 날 {len(calm)}, 진짜 {len(hits)}, 헛것 {len(false)}, 놓침 {len(missed)}")


def draw(d):
    P = d.P
    ax = d.chart("지켜본 날(일)", "소 21마리(한 줄에 한 마리)", rect=(0.055, 0.13, 0.755, 0.83), xlim=(0, 101), ylim=(0, 22),
                 xticks=[1, 20, 40, 60, 80, 100], yticks=[])
    ax.scatter([x + 1 for x, _ in calm], [y + 1 for _, y in calm], s=3, color=P["edge"], alpha=0.45, lw=0, zorder=1)
    ax.scatter([x + 1 for x, _ in hits], [y + 1 for _, y in hits], s=46, color=P["accent"], lw=0, zorder=3)
    ax.scatter([x + 1 for x, _ in false], [y + 1 for _, y in false], s=46, color=P["orange"], lw=0, zorder=3)
    ax.scatter([x + 1 for x, _ in missed], [y + 1 for _, y in missed], s=44, facecolor=P["bg"], edgecolor=P["accent"],
               lw=1.5, zorder=3)
    side = dict(transform=ax.transAxes, va="center", ha="left", fontsize=11)
    for y, face, edge, label, color in ((0.86, "accent", "accent", "진짜 알림 90번", "accent"),
                                        (0.74, "orange", "orange", "헛알림 100번", "orange"),
                                        (0.62, "bg", "accent", "놓친 발정 10번", "text")):
        ax.scatter([1.035], [y], s=60, facecolor=P[face], edgecolor=P[edge], lw=1.5, transform=ax.transAxes, clip_on=False)
        ax.text(1.06, y, label, color=P[color], **side)
    ax.text(1.025, 0.44, "작은 점은 아무 일\n없이 지나간 날", color=P["dim"], **{**side, "fontsize": 10.5})
    ax.text(1.025, 0.06, "예시 자료", color=P["dim"], **{**side, "fontsize": 10.5})


diagram("26-heat-calendar", draw, w=10.8, h=4.9)
