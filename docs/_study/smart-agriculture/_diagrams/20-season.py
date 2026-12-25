"""20장 2절: 콩 한 철의 기준 증발산량과 콩밭이 쓴 물.

기상청 전주 관측소의 2025년 6월 20일~10월 22일 기록(최고와 최저기온, 평균 습도, 평균 풍속, 일조시간)을
FAO-56의 식에 넣어 셈한 하루 값[mm]이다. 그림에는 앞뒤 사흘씩 묶은 이레 평균을 그린다.
"""
import numpy as np

from _common import diagram

ET0 = np.array([
    2.8, 2.1, 5.0, 5.8, 2.4, 3.4, 4.6, 5.6, 5.4, 5.9, 5.7, 4.5, 6.2, 5.9, 5.4, 5.1, 5.1, 5.1, 4.7, 7.0, 6.6, 7.5, 6.7, 2.9, 3.3,
    2.5, 2.4, 2.3, 3.3, 2.3, 5.4, 4.0, 5.5, 4.5, 5.4, 5.9, 6.3, 6.3, 5.8, 5.9, 5.9, 5.5, 6.4, 5.8, 2.5, 3.4, 4.9, 2.9, 4.0, 3.7,
    2.4, 5.4, 2.3, 2.1, 4.0, 4.9, 4.9, 5.5, 5.3, 5.2, 5.2, 5.2, 5.1, 5.4, 5.3, 5.3, 5.1, 2.3, 4.5, 3.9, 5.0, 5.3, 3.8, 3.8, 2.3,
    4.6, 3.5, 4.2, 4.2, 2.3, 2.0, 1.8, 3.7, 4.3, 2.0, 2.2, 3.0, 2.4, 3.6, 2.3, 2.7, 2.4, 2.3, 3.4, 2.7, 3.6, 2.4, 1.7, 3.4, 3.0,
    1.6, 2.6, 2.8, 3.3, 1.8, 1.4, 1.8, 1.7, 1.5, 2.0, 2.1, 2.8, 2.8, 3.3, 1.5, 1.3, 1.4, 1.8, 1.4, 2.3, 1.2, 1.5, 2.2, 1.3, 2.0,
])
# 심은 뒤 지난 날과 그때의 작물계수(FAO-56 표 12). 단계의 길이는 민지네 콩의 달력에 맞췄다
KC = np.interp(np.arange(len(ET0)), [0, 20, 45, 100, 124], [0.4, 0.4, 1.15, 1.15, 0.5])


def smooth(v):
    pad = np.pad(v, 3, mode="edge")
    return np.convolve(pad, np.ones(7) / 7, mode="valid")


def draw(d):
    P = d.P
    day = np.arange(len(ET0))
    ax = d.chart("", "하루에 나간 물(mm)", rect=(0.07, 0.10, 0.80, 0.83), xlim=(0, 124), ylim=(0, 7.4),
                 xticks=[11, 42, 73, 103], yticks=[0, 2, 4, 6])
    ax.set_xticklabels(["7월 1일", "8월 1일", "9월 1일", "10월 1일"])
    grass, bean = smooth(ET0), smooth(ET0 * KC)
    ax.fill_between(day, grass, bean, color=P["edge"], alpha=0.16, lw=0)
    ax.plot(day, grass, color=P["orange"], lw=2.4)
    ax.plot(day, bean, color=P["accent"], lw=2.4)
    ax.text(125.5, grass[-1] + 0.25, "잔디밭\n(기준 증발산량)", color=P["orange"], fontsize=11, va="center")
    ax.text(125.5, bean[-1] - 0.25, "콩밭", color=P["accent"], fontsize=11, va="center")
    for x0, x1, label in ((0, 20, "싹이 작다\nx 0.4"), (45, 100, "잎이 땅을 덮고 꽃과 꼬투리가 달린다\nx 1.15"), (100, 124, "잎이 진다\nx 0.5까지")):
        ax.plot([x0 + 0.8, x1 - 0.8], [0.22, 0.22], color=P["dim"], lw=1.6)
        ax.text((x0 + x1) / 2, 0.72, label, color=P["text"], fontsize=10.5, ha="center", va="center", linespacing=1.35)


if __name__ == "__main__":
    diagram("20-season", draw, w=11, h=4.9)
    print("한 철 콩밭 %.0f mm, 잔디밭 %.0f mm" % ((ET0 * KC).sum(), ET0.sum()))
