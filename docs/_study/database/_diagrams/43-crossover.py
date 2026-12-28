"""43장 5절: 잇는 주문의 수를 늘려 가며 세 방법으로 잰 시간 (light/dark PNG).

PostgreSQL 18, 회원 30만과 주문 100만. WHERE o.id > 1000000 - N의 N을 바꾸고 enable_* 설정으로 한 방법만 남겨
번갈아 7~21번씩 돌린 가운데 값(밀리초)이다. 병렬 실행과 JIT는 껐다.
"""
from _common import diagram

N = [20, 100, 1000, 3000, 10000, 30000, 100000, 300000, 1000000]
NL = [0.21, 0.29, 1.57, 3.51, 12.0, 46.1, 122.2, 418.8, 591.5]
HASH = [34.9, 30.8, 35.8, 33.0, 34.6, 44.2, 52.7, 99.5, 188.8]
MERGE = [12.9, 16.2, 17.6, 17.2, 18.6, 24.2, 36.7, 102.2, 409.7]


def draw(d):
    P = d.P
    ax = d.chart("잇는 주문의 수", "걸린 시간(밀리초)", rect=(0.085, 0.14, 0.80, 0.83))
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(14, 1500000)
    ax.set_ylim(0.13, 1500)
    ax.set_xticks([20, 100, 1000, 10000, 100000, 1000000])
    ax.set_xticklabels(["20", "100", "1천", "1만", "10만", "100만"])
    ax.set_yticks([1, 10, 100, 1000])
    ax.set_yticklabels(["1", "10", "100", "1,000"])
    ax.minorticks_off()
    ax.grid(axis="y", color=P["edge"], lw=0.6, alpha=0.35, zorder=0)
    ax.set_axisbelow(True)
    for ys, color, name, dy in ((NL, P["accent"], "중첩 루프", 1.22), (MERGE, P["violet"], "정렬 병합", 0.82), (HASH, P["orange"], "해시 조인", 0.98)):
        ax.plot(N, ys, color=color, lw=2.4, marker="o", ms=6, mec=P["bg"], mew=1.2, zorder=4, solid_capstyle="round")
        ax.text(1200000, ys[-1] * dy, name, fontsize=11, color=P["text"], ha="left", va="center", zorder=5, clip_on=False)


diagram("43-crossover", draw, w=9.4, h=4.3)
