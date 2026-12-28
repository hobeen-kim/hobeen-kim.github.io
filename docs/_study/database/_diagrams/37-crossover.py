"""37장 1절: 조건이 고르는 비율에 따라 인덱스로 읽는 시간과 풀 테이블 스캔의 시간 (light/dark PNG).

shop_big의 주문 100만 건에서 member_id <= k의 k를 바꿔 가며 19번씩 잰 가운데 값(밀리초). 페이지는 모두 버퍼 풀에 있었다.
"""
from _common import diagram

PCT = [0.5, 1, 2, 3, 4, 5, 6, 8, 10, 15, 20]
INDEX = [9.4, 14.6, 30.0, 40.1, 54.3, 71.7, 83.2, 116.2, 128.4, 243.2, 290.3]
FULL = [62.0, 66.1, 67.0, 63.5, 63.1, 65.4, 66.6, 68.7, 66.9, 72.4, 75.3]
CROSS = (4.6, 64.4)


def draw(d):
    P = d.P
    ax = d.chart("조건이 고르는 행의 비율(%)", "걸린 시간(밀리초)", rect=(0.085, 0.165, 0.90, 0.80),
                 xlim=(0, 24), ylim=(0, 310), xticks=range(0, 21, 5), yticks=range(0, 301, 100), grid=True)
    for ys, color, name in ((INDEX, P["accent"], "인덱스로 읽기"), (FULL, P["orange"], "풀 테이블 스캔")):
        ax.plot(PCT, ys, color=color, lw=2.4, marker="o", ms=6.5, mec=P["bg"], mew=1.3, zorder=4, solid_capstyle="round")
        ax.text(PCT[-1] + 0.45, ys[-1], name, fontsize=11, color=P["text"], ha="left", va="center", zorder=5)
    x, y = CROSS
    ax.plot([x, x], [y + 12, y + 78], color=P["dim"], lw=1.0, zorder=3)
    ax.text(x, y + 84, "여기서 뒤집힌다(약 5%)", fontsize=10.5, color=P["text"], ha="center", va="bottom", zorder=5)


diagram("37-crossover", draw, w=9.4, h=3.9)
