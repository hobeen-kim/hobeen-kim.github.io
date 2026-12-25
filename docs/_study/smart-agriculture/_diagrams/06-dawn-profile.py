"""6장 1절: 맑은 새벽의 들과 언덕. 예보는 5 km 칸에 숫자 하나, 우리 밭은 자리마다 다르다."""
import numpy as np

from _common import diagram


def ground(x):
    """왼쪽의 낮은 들에서 오른쪽 언덕으로 올라가는 땅의 높이."""
    return 7.5 + 13.5 / (1 + np.exp(-(x - 63) / 5.2))


def draw(d):
    P, ax = d.P, d.ax
    x = np.linspace(0, 100, 400)
    y = ground(x)
    ax.fill_between(x, 0, y, color=P["green"], zorder=1, lw=0)
    ax.plot(x, y, color=P["edge"], lw=1.4, zorder=2)

    # 낮은 곳에 고인 찬 공기
    low = y < 13.6
    ax.fill_between(x[low], y[low], 13.6, color=P["blue"], alpha=0.95, zorder=1.5, lw=0)
    d.text(29.5, 11.9, "찬 공기가 고인다", size=10.5)

    # 하늘로 나가는 열
    for px in (7, 40.5, 96.5):
        base = max(ground(px), 13.6) + 1.2
        d.arrow(px, base, px, base + 7.5, color=P["orange"], lw=1.6, ls="--")
    d.text(39, 19.2, "땅의 열이\n하늘로 나간다", size=10, color=P["orange"], ha="right")

    # 비탈을 타고 흘러내리는 찬 공기
    for a, b in ((77.5, 70.5), (69, 63.2)):
        d.arrow(a, ground(a) + 1.5, b, ground(b) + 1.5, lw=2.0)

    # 재 본 자리
    for px, name, temp in ((18, "앞들 논", "-1.0 °C"), (55, "온실 앞마당", "0.5 °C"), (86, "언덕 밭", "1.5 °C")):
        gy = ground(px)
        ax.plot([px, px], [gy, gy + 7.4], color=P["text"], lw=1.6, zorder=4)
        d.box(px - 7, gy + 7.4, 14, 5.0, P["bg"], ec=P["accent"], lw=1.6)
        d.text(px, gy + 9.9, temp, size=13, weight="bold")
        d.text(px, gy / 2, name, size=11)

    # 예보의 한 칸
    ax.plot([2, 2, 98, 98], [38.2, 39.8, 39.8, 38.2], color=P["dim"], lw=1.5, zorder=3)
    d.text(50, 42.6, "예보: 가로세로 5 km 한 칸에 3 °C 하나", size=13, weight="bold")


diagram("06-dawn-profile", draw, w=11, h=4.9, xmax=100, ymax=45)
