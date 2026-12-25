"""10장 1절: 건강한 잎, 누레진 잎, 마른 맨흙의 반사율 곡선(400~1000 nm).

잎은 모형 PROSPECT-D(엽록소 45와 15 ug/cm2), 흙은 prosail 2.0.5에 든 마른 흙의 자료다.
"""
from _common import diagram

WL = list(range(400, 1001, 10))
LEAF = [4.3, 4.3, 4.2, 4.2, 4.1, 4.1, 4.1, 4.2, 4.2, 4.3, 4.9, 6.8, 10.7, 14.2, 14.5, 13.9, 12.9, 10.7, 8.7, 7.6,
        7.1, 6.4, 5.6, 5.4, 4.9, 4.2, 3.9, 3.6, 3.5, 4.6, 11.5, 21.2, 29.6, 36.3, 40.5, 42.4, 43.4, 44.3, 44.6, 44.6,
        44.7, 44.7, 44.7, 44.6, 44.6, 44.6, 44.6, 44.6, 44.6, 44.5, 44.5, 44.5, 44.4, 44.3, 44.1, 43.8, 43.4, 43.3,
        43.3, 43.3, 43.4]
PALE = [4.4, 4.4, 4.5, 4.5, 4.5, 4.6, 5.1, 5.4, 5.6, 6.2, 7.9, 11.0, 15.9, 20.9, 24.3, 26.3, 26.2, 23.6, 20.8, 19.1,
        18.2, 16.9, 15.2, 14.6, 13.3, 10.9, 9.1, 6.6, 6.4, 12.5, 24.7, 33.4, 38.5, 41.6, 43.2, 43.9, 44.2, 44.5, 44.6,
        44.6, 44.7, 44.7, 44.7, 44.6, 44.6, 44.6, 44.6, 44.6, 44.6, 44.5, 44.5, 44.5, 44.4, 44.3, 44.1, 43.8, 43.4,
        43.3, 43.3, 43.3, 43.4]
SOIL = [23.8, 23.4, 22.9, 22.5, 22.1, 22.2, 22.3, 22.5, 22.7, 22.9, 23.3, 23.9, 24.4, 24.9, 25.4, 25.9, 26.4, 26.8,
        27.3, 27.8, 28.3, 28.8, 29.4, 29.9, 30.3, 30.8, 31.5, 32.1, 32.7, 33.2, 33.6, 34.2, 34.7, 35.4, 35.8, 36.3,
        37.0, 37.3, 37.7, 38.2, 38.6, 39.1, 39.6, 40.1, 40.3, 40.8, 41.1, 41.5, 41.9, 42.3, 42.5, 42.8, 43.2, 43.7,
        43.9, 44.2, 44.4, 44.6, 44.9, 45.2, 45.6]


def draw(d):
    P = d.P
    ax = d.chart("빛의 파장(nm)", "반사율(%)", rect=(0.075, 0.135, 0.90, 0.78), xlim=(400, 1000), ylim=(0, 56),
                 xticks=range(400, 1001, 100), yticks=[0, 10, 20, 30, 40, 50])
    ax.axvspan(400, 700, color=P["gray"], lw=0, zorder=0)
    for lo, hi, name, color in ((649, 680, "빨강", "brown"), (774, 892, "근적외선", "blue")):   # Sentinel-2의 B4와 B8
        ax.axvspan(lo, hi, ymax=0.925, color=P[color], lw=0, zorder=1)
        ax.text((lo + hi) / 2, 49.7, name, color=P["text"], fontsize=10.5, ha="center", va="center", zorder=5)
    ax.plot(WL, SOIL, color=P["violet"], lw=2.4, zorder=3)
    ax.plot(WL, PALE, color=P["orange"], lw=2.4, zorder=3)
    ax.plot(WL, LEAF, color=P["accent"], lw=2.6, zorder=4)
    ax.text(535, 53.9, "눈에 보이는 빛", color=P["dim"], fontsize=11, ha="center", va="center")
    ax.text(850, 53.9, "눈에 보이지 않는 빛", color=P["dim"], fontsize=11, ha="center", va="center")
    ax.text(446, 26.0, "마른 맨흙", color=P["violet"], fontsize=11.5, ha="center", va="center")
    ax.text(590, 23.4, "누레진 잎", color=P["orange"], fontsize=11.5, ha="left", va="center")
    ax.text(545, 5.2, "건강한 잎", color=P["accent"], fontsize=11.5, ha="center", va="center")
    ax.annotate("붉은 끝", (707, 18.5), (727, 11.0), color=P["text"], fontsize=11, ha="left", va="center",
                arrowprops=dict(arrowstyle="-|>", color=P["dim"], lw=1.4))


diagram("10-spectra", draw, w=11, h=5.2)
