"""40장 3절: 지역마다 회원의 실제 비율과, 통계가 없을 때 어느 지역이든 10퍼센트라고 보는 어림 (light/dark PNG).

비율은 shop_big의 회원 30만 명을 센 값이다. 서울에는 회원이 없다.
"""
from _common import diagram

REGION = [("전남", 30.0), ("경북", 17.9), ("전북", 14.0), ("충남", 12.0), ("경남", 10.0),
          ("경기", 8.0), ("강원", 5.0), ("제주", 2.0), ("서울", 0.0)]


def draw(d):
    P = d.P
    ax = d.chart("", "회원의 비율(%)", rect=(0.085, 0.11, 0.90, 0.85), xlim=(-0.6, 10.6), ylim=(0, 34),
                 xticks=range(len(REGION)), yticks=range(0, 31, 10), grid=True)
    ax.set_xticklabels([n for n, _ in REGION])
    ax.tick_params(axis="x", labelsize=11, length=0, colors=P["text"])
    for i, (_, v) in enumerate(REGION):
        ax.bar(i, v, width=0.62, color=P["accent"], zorder=3)
        inside = v >= 5
        ax.text(i, 0.9 if inside else v + 0.7, f"{v:g}", fontsize=10.5, color=P["bg"] if inside else P["text"],
                ha="center", va="bottom", zorder=6)
    ax.plot([-0.6, 8.5], [10, 10], color=P["orange"], lw=2.2, ls=(0, (5, 3)), zorder=5)
    ax.text(8.65, 10, "통계가 없으면\n어디든 10", fontsize=10.5, color=P["text"], ha="left", va="center", zorder=6)


diagram("40-region-guess", draw, w=9.4, h=3.7)
