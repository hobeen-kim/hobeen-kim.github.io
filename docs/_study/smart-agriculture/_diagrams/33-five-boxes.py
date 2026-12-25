"""33장 2절: 수확을 이루는 다섯 칸과 저마다 정해지는 때. 이삭과 낟알 수는 2026년 조사, 나머지는 흔한 값."""
from datetime import date

from _common import diagram, plt

DAY = lambda m, d: (date(2026, m, d) - date(2026, 5, 1)).days
ROWS = [
    ("1 ㎡의 포기", "16포기", DAY(5, 30), DAY(6, 6)),
    ("포기마다의 이삭", "22.2개", DAY(6, 6), DAY(7, 14)),
    ("이삭마다의 낟알", "86.4알", DAY(7, 14), DAY(8, 15)),
    ("여문 낟알의 비율", "85 %", DAY(8, 5), DAY(9, 28)),
    ("현미 천 알의 무게", "22 g", DAY(8, 15), DAY(9, 28)),
]
NOW = DAY(9, 3)


def draw(d):
    P = d.P
    ax = d.chart("", "", rect=(0.185, 0.12, 0.665, 0.79), xlim=(DAY(5, 20), DAY(10, 12)), ylim=(4.6, -0.6),
                 xticks=[DAY(m, 1) for m in range(6, 11)], yticks=[])
    ax.set_xticklabels([f"{m}월 1일" for m in range(6, 11)])
    ax.axvline(NOW, color=P["text"], lw=1.4, ls=(0, (4, 3)), zorder=4)
    ax.text(NOW, -0.78, "9월 초", color=P["text"], fontsize=12, ha="center", va="bottom")
    for i, (name, value, a, b) in enumerate(ROWS):
        for x0, x1, color in ((a, min(b, NOW), "accent"), (NOW, b, "orange")):
            if x1 > x0:
                ax.barh(i, x1 - x0, 0.52, left=x0, color=P[color], zorder=3)
        ax.text(DAY(5, 20) - 2, i, name, color=P["text"], fontsize=12, ha="right", va="center", clip_on=False)
        ax.text(DAY(10, 14), i, value, color=P["text"], fontsize=12, ha="left", va="center", clip_on=False)
    ax.text(DAY(5, 30) + 9, 0, "모내기", color=P["dim"], fontsize=11, ha="left", va="center")
    ax.text(DAY(7, 14) + 2, 1, "새끼치기", color=P["dim"], fontsize=11, ha="left", va="center")
    ax.text(DAY(7, 14) - 2, 2, "이삭이 생기는 때", color=P["dim"], fontsize=11, ha="right", va="center")
    ax.text(DAY(8, 5) - 2, 3.5, "여무는 때", color=P["dim"], fontsize=11, ha="right", va="center")


diagram("33-five-boxes", draw, w=10.6, h=4.2)
