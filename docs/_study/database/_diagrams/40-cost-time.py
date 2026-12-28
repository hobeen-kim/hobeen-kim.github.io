"""40장 4절: 완료된 주문을 찾는 두 길을 옵티마이저가 셈한 비용과 실제로 걸린 시간 (light/dark PNG).

비용은 옵티마이저 트레이스에 적힌 값, 시간은 월별 보고서를 열 번씩 돌린 가운데 값(밀리초)이다.
"""
from _common import diagram

NAMES = ("인덱스로", "풀 테이블 스캔")


def bars(d, rect, title, values, labels, xmax, names):
    P = d.P
    ax = d.chart("", "", rect=rect, xlim=(0, xmax), ylim=(-0.65, 1.65), xticks=[], yticks=[])
    ax.spines["bottom"].set_visible(False)
    for y, v, s, color in zip((1, 0), values, labels, (P["accent"], P["orange"])):
        ax.barh(y, v, height=0.52, color=color, zorder=3)
        ax.text(v + xmax * 0.02, y, s, fontsize=11, color=P["text"], ha="left", va="center")
    if names:
        for y, n in zip((1, 0), NAMES):
            ax.text(-xmax * 0.03, y, n, fontsize=11, color=P["text"], ha="right", va="center")
    ax.plot([0, 0], [-0.45, 1.45], color=P["edge"], lw=1.0)
    ax.text(0, 1.82, title, fontsize=11, color=P["dim"], ha="left", va="bottom")


def draw(d):
    bars(d, (0.16, 0.06, 0.38, 0.72), "옵티마이저가 셈한 비용", (52184, 100642), ("52,184", "100,642"), 128000, True)
    bars(d, (0.60, 0.06, 0.38, 0.72), "실제로 걸린 시간", (0.62, 0.25), ("0.62초", "0.25초"), 0.79, False)


diagram("40-cost-time", draw, w=9.4, h=2.3)
