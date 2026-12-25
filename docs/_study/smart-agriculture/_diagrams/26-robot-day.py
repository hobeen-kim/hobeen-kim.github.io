"""26장 2절: 사람이 짤 때와 로봇이 짤 때의 하루.

사람의 시간은 국산 로봇을 들인 농가의 말(한 번에 1시간 40~50분이 40~50분으로)의 가운데를 썼고,
로봇은 60마리가 하루 2.4번씩, 한 번에 7분 34초 걸린다고 놓았다. 하루의 어느 때인지는 지어냈다.
"""
import random

from _common import diagram

VISITS, MIN = round(60 * 2.4), 7 + 34 / 60
WASH = ((9.5, 10.5), (21.5, 22.5))
SPANS = ((0, 9.5), (10.5, 21.5), (22.5, 24))
rng = random.Random(7)


def visits():
    """씻는 두 시간을 뺀 22시간에 144번을 흩는다. 밤 1시부터 4시까지는 조금 뜸하다."""
    room = sum(b - a for a, b in SPANS)
    share, out, left = [], [], VISITS
    for i, (a, b) in enumerate(SPANS):
        n = left if i == len(SPANS) - 1 else round(VISITS * (b - a) / room)
        left -= n
        share.append(((a, b), n))
    for (a, b), n in share:
        idle = (b - a) - n * MIN / 60
        weight = [rng.uniform(0.4, 1.6) * (2.4 if 1 < a + (b - a) * k / n < 4 else 1) for k in range(n)]
        t = a
        for w in weight:
            t += idle * w / sum(weight)
            out.append(t)
            t += MIN / 60
    return out


STARTS = visits()
print(f"{len(STARTS)}번, 짜는 시간 {len(STARTS) * MIN / 60:.1f}시간, 비는 시간 {22 - len(STARTS) * MIN / 60:.1f}시간")


def draw(d):
    P = d.P
    ax = d.chart("하루의 시각", "", rect=(0.17, 0.19, 0.79, 0.77), xlim=(0, 24), ylim=(-0.55, 2.75),
                 xticks=range(0, 25, 3), yticks=[])
    ax.set_xticklabels([f"{h}시" for h in range(0, 25, 3)])
    for y, name in ((2, "손으로 짤 때\n사람의 일"), (1, "로봇을 들인 뒤\n로봇의 일"), (0, "로봇을 들인 뒤\n사람의 일")):
        ax.text(-0.35, y, name, ha="right", va="center", fontsize=10.5, color=P["text"], linespacing=1.3)
        ax.axhline(y - 0.5, color=P["edge"], lw=0.6, alpha=0.4, zorder=1)
    for s in (5.5, 17.5):
        ax.barh(2, 1.75, left=s, height=0.5, color=P["orange"], zorder=3)
        ax.text(s + 0.875, 2.34, "1시간 45분", ha="center", va="bottom", fontsize=10.5, color=P["orange"])
        ax.barh(0, 0.75, left=s + 0.5, height=0.5, color=P["orange"], zorder=3)
        ax.text(s + 0.875, 0.34, "45분", ha="center", va="bottom", fontsize=10.5, color=P["orange"])
    ax.barh([1] * len(STARTS), MIN / 60, left=STARTS, height=0.5, color=P["accent"], zorder=3)
    for a, b in WASH:
        ax.barh(1, b - a, left=a, height=0.5, color=P["violet"], alpha=0.8, zorder=3)
        ax.text((a + b) / 2, 1.34, "씻기", ha="center", va="bottom", fontsize=10.5, color=P["violet"])
    ax.text(3.2, 1.34, "한 칸이 소 한 마리, 144번", ha="center", va="bottom", fontsize=10.5, color=P["accent"])
    ax.text(23.9, -0.42, "예시 자료", ha="right", va="bottom", fontsize=10, color=P["dim"])


diagram("26-robot-day", draw, w=10.8, h=4.2)
