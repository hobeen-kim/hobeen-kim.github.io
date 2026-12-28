"""42장 1절: 트럭 쿼리의 427밀리초가 어느 단계에서 들었는지 (light/dark PNG).

회원을 읽고 거르는 단계는 52.3밀리초, 주문을 찾는 단계는 0.00408밀리초씩 90,024번이다.
"""
from _common import diagram

PARTS = [(52.3, "gray"), (0.00408 * 90024, "accent"), (427 - 52.3 - 0.00408 * 90024, "gray")]


def draw(d):
    P = d.P
    ax = d.chart("걸린 시간(밀리초)", "", rect=(0.03, 0.27, 0.94, 0.44), xlim=(0, 432), ylim=(-0.6, 0.6),
                 xticks=range(0, 401, 100), yticks=[])
    x = 0
    for v, color in PARTS:
        ax.barh(0, v, left=x, height=0.86, color=P[color], edgecolor=P["edge"], lw=1.0, zorder=3)
        x += v
    ax.text(52.3 / 2, 0.72, "회원을 읽고 거르기\n52밀리초, 1번", fontsize=10, color=P["text"], ha="center", va="bottom", zorder=5)
    ax.text(52.3 + 184, 0, "주문을 찾고 거르기: 0.004밀리초씩 90,024번이면 367밀리초", fontsize=10.8, color=P["bg"],
            ha="center", va="center", zorder=5)


diagram("42-where-time", draw, w=9.4, h=1.9)
