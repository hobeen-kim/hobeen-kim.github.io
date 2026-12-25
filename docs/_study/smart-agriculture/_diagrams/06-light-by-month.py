"""6장 3절: 딸기 한 철 동안 온실 안에 들어온 하루 빛의 양.

기상청 과거관측(전주, 요소별 일조시간)의 달 평균에서 FAO-56의 식으로 일사량을 셈하고, 1 MJ에 2 mol을 곱한 다음
비닐과 뼈대를 지나는 몫 60퍼센트를 곱했다. 본문의 코드와 같은 셈이다.
"""
from math import acos, cos, pi, radians, sin, tan

from _common import diagram, plt

LAT, THROUGH, MOL = 35.8, 0.60, 2.0
# 달, 1월 1일부터 센 그달의 가운데 날, 하루 평균 일조시간
SEASON = [("9월", 259, 4.4), ("10월", 289, 4.6), ("11월", 320, 7.2), ("12월", 350, 5.3), ("1월", 16, 6.4),
          ("2월", 46, 7.1), ("3월", 75, 7.3), ("4월", 106, 6.9), ("5월", 136, 8.0)]


def light(day, hours):
    lat, tilt = radians(LAT), 0.409 * sin(2 * pi * day / 365 - 1.39)
    half = acos(-tan(lat) * tan(tilt))
    top = 24 * 60 / pi * 0.0820 * (1 + 0.033 * cos(2 * pi * day / 365)) \
        * (half * sin(lat) * sin(tilt) + cos(lat) * cos(tilt) * sin(half))
    return (0.25 + 0.50 * hours / (24 / pi * half)) * top * MOL * THROUGH


def draw(d):
    P = d.P
    ax = d.chart("2025년 9월부터 2026년 5월까지", "온실 안 하루 빛의 양(mol/㎡)", rect=(0.075, 0.14, 0.785, 0.80),
                 xlim=(-0.6, 8.6), ylim=(0, 30), xticks=range(9), yticks=[0, 5, 10, 15, 20, 25, 30])
    ax.set_xticklabels([m for m, _, _ in SEASON])
    ax.add_patch(plt.Rectangle((-0.6, 20), 9.2, 5, facecolor=P["green"], edgecolor="none", zorder=0))
    ax.axhline(12, color=P["orange"], lw=1.8, ls=(0, (5, 3)), zorder=4)
    for i, (_, day, hours) in enumerate(SEASON):
        mol = light(day, hours)
        ax.bar(i, mol, width=0.62, color=P["accent"], zorder=3)
        ax.text(i, 1.2, f"{mol:.0f}", color=P["bg"], fontsize=13, ha="center", va="bottom", zorder=5)
    ax.text(8.75, 22.5, "딸기에\n알맞은 양", color=P["text"], fontsize=11, ha="left", va="center")
    ax.text(8.75, 12, "적어도\n있어야 할 양", color=P["orange"], fontsize=11, ha="left", va="center")


if __name__ == "__main__":
    for month, day, hours in SEASON:
        print(month, round(light(day, hours), 1))
    diagram("06-light-by-month", draw, w=11, h=4.9)
