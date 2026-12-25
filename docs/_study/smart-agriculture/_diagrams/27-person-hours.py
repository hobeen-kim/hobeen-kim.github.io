"""27장 5절: 앞들 논 4 ha를 한 번 가는 동안 사람이 쓰는 시간."""
from _common import diagram

RATE = 3.5 * 2.4 * (1 - 0.03) * 0.75 / 10          # 한 시간에 가는 넓이 [ha]
HOURS = 4 / RATE
CALLS = HOURS * 4 / 34                             # 30분 일하고 4분 부른다(가정)
MOVES = 9 * 10 / 60                                # 필지를 아홉 번 옮긴다. 한 번에 10분(가정)
BARS = [("운전석에 앉아서", "", HOURS, 0), ("논둑에 서서", "", HOURS, 0),
        ("온실에서", "4 ha 한 필지라면", CALLS, 0), ("온실에서", "0.4 ha 열 필지라면", CALLS, MOVES)]


def clock(h):
    m = round(h * 60)
    return f"{m // 60}시간 {m % 60}분" if m >= 60 else f"{m}분"


def draw(d):
    P = d.P
    ax = d.chart("준호가 쓰는 시간(시간)", "", rect=(0.225, 0.155, 0.74, 0.80), xlim=(0, 7.9), ylim=(-0.55, 3.62), xticks=range(0, 8), yticks=[])
    for i, (who, note, look, move) in enumerate(BARS):
        y = 3 - i
        ax.barh(y, look, height=0.52, color=P["accent"], zorder=3)
        if move:
            ax.barh(y, move, left=look, height=0.52, color=P["orange"], zorder=3)
            ax.text(look + move / 2, y - 0.43, "옮겨 주기", color=P["orange"], fontsize=10.5, ha="center", va="center")
            ax.text(look / 2, y - 0.43, "살피기", color=P["accent"], fontsize=10.5, ha="center", va="center")
        ax.text(look + move + 0.1, y, clock(look + move), color=P["text"], fontsize=12, va="center", fontweight="bold")
        ax.text(-0.12, y + (0.15 if note else 0), who, color=P["text"], fontsize=12, ha="right", va="center", clip_on=False)
        if note:
            ax.text(-0.12, y - 0.17, note, color=P["dim"], fontsize=10, ha="right", va="center", clip_on=False)
    ax.text(7.85, 0.62, "가정: 30분 일할 때마다 4분,\n필지를 옮길 때마다 10분", color=P["dim"], fontsize=10, ha="right", va="center", linespacing=1.4)
    print("시간", [round(b[2] + b[3], 2) for b in BARS])


diagram("27-person-hours", draw, w=10.5, h=4.6)
