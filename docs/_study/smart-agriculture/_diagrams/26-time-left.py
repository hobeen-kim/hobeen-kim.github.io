"""26장 3절: 전기가 끊긴 뒤 손쓸 수 있는 시간. 온실은 23장의 모형, 닭장은 켄터키대의 안내서."""
from _common import diagram

ROWS = [("겨울 온실\n(보온커튼 침)", 162, "2.7시간"), ("겨울 온실\n(커튼 걷힘)", 78, "1.3시간")]


def draw(d):
    P = d.P
    ax = d.chart("전기가 끊긴 뒤 남은 시간(분)", "", rect=(0.15, 0.20, 0.81, 0.76), xlim=(0, 182), ylim=(-0.55, 2.55),
                 xticks=range(0, 181, 30), yticks=[])
    for i, (name, minutes, label) in enumerate(ROWS):
        y = 2 - i
        ax.barh(y, minutes, height=0.52, color=P["accent"], zorder=3)
        ax.text(-2.5, y, name, ha="right", va="center", fontsize=11, color=P["text"])
        ax.text(minutes + 2.5, y, label, ha="left", va="center", fontsize=12, color=P["text"])
    ax.barh(0, 20, height=0.52, color=P["orange"], zorder=3)
    ax.barh(0, 10, left=20, height=0.52, color=P["orange"], alpha=0.45, zorder=3)
    ax.text(-2.5, 0, "36 °C를 넘은\n여름 닭장", ha="right", va="center", fontsize=11, color=P["text"])
    ax.text(32.5, 0, "20~30분", ha="left", va="center", fontsize=12, color=P["text"])


diagram("26-time-left", draw, w=10.2, h=3.6)
