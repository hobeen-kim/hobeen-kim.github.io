"""18장 1절: 계량표로 그린 앞들 논 열 필지와, 1번 논 하나를 10 m 칸으로 나눈 속(예시 자료).

배치는 1장의 농장 지도(01-farm-map.py)와 같다. 필지는 폭 40 m, 길이 100 m이고 가운데 길 쪽에 물꼬가 있다.
"""
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, to_rgb

from _common import diagram, plt

# 벼 수확 [kg/10a, 수분 15 %]. 윗줄이 1~5번, 아랫줄이 6~10번이고 위가 북쪽이다
FIELDS = [[670, 705, 765, 780, 675], [685, 770, 785, 760, 660]]
INSIDE = np.array([                              # 1번 논. 폭 40 m, 길이 100 m. 평균은 670
    [430, 440, 510, 600],
    [450, 460, 530, 620],
    [480, 500, 580, 660],
    [560, 590, 650, 690],
    [650, 680, 720, 700],
    [720, 740, 760, 740],
    [760, 790, 800, 740],
    [790, 820, 830, 720],
    [800, 810, 790, 700],
    [780, 770, 750, 690],
])
LOW, HIGH = 420, 840
PATH = 14                                        # 가운데 길의 폭 [m]. 보기 좋게 넓혔다


def draw(d):
    P = d.P
    ramp = LinearSegmentedColormap.from_list("ramp", [P["chip"], P["green"], P["accent"]])

    def shade(v):
        return ramp((v - LOW) / (HIGH - LOW))

    def ink(v):                                  # 칸의 밝기에 맞춰 글자색을 고른다
        lum = np.dot(shade(v)[:3], (0.299, 0.587, 0.114))
        return max((P["text"], P["bg"]), key=lambda c: abs(np.dot(to_rgb(c), (0.299, 0.587, 0.114)) - lum))

    def axes(rect, w, h):
        ax = d.fig.add_axes(rect)
        ax.set_xlim(-1, w + 1)
        ax.set_ylim(h + 1, -1)
        ax.set_aspect("equal")
        ax.axis("off")
        return ax

    left = axes((0.015, 0.065, 0.585, 0.82), 200, 200 + PATH)
    for r, row in enumerate(FIELDS):
        top = r * (100 + PATH)
        for c, v in enumerate(row):
            mine = (r, c) == (0, 0)
            left.add_patch(plt.Rectangle((c * 40, top), 40, 100, facecolor=shade(v), edgecolor=P["text"] if mine else P["edge"],
                                         lw=2.8 if mine else 1.2, zorder=4 if mine else 2))
            left.text(c * 40 + 20, top + 40, f"{r * 5 + c + 1}번", fontsize=11, color=ink(v), ha="center", va="center", zorder=5)
            left.text(c * 40 + 20, top + 58, f"{v}", fontsize=14.5, color=ink(v), ha="center", va="center", zorder=5)
    left.add_patch(plt.Rectangle((0, 100), 200, PATH, facecolor=P["gray"], edgecolor="none", zorder=1))

    right = axes((0.69, 0.065, 0.30, 0.82), 40, 100)
    for (r, c), v in np.ndenumerate(INSIDE):
        right.add_patch(plt.Rectangle((c * 10, r * 10), 10, 10, facecolor=shade(v), edgecolor=P["bg"], lw=1.4, zorder=2))
        right.text(c * 10 + 5, r * 10 + 5, f"{v}", fontsize=11, color=ink(v), ha="center", va="center", zorder=5)
    right.add_patch(plt.Rectangle((0, 0), 40, 100, facecolor="none", edgecolor=P["text"], lw=2.8, zorder=6, clip_on=False))
    right.plot([0.9, 29.3, 29.3, 19.3, 19.3, 0.9, 0.9], [0.9, 0.9, 19.3, 19.3, 29.3, 29.3, 0.9], color=P["orange"], lw=2.8, zorder=7)
    right.text(-2.5, 15, "쓰러진\n모퉁이", fontsize=11, color=P["orange"], ha="right", va="center", linespacing=1.3)
    right.text(-2.5, 95, "물꼬 쪽", fontsize=10.5, color=P["dim"], ha="right", va="center")

    d.text(30.7, 47.2, "계량표로 그린 앞들 논 열 필지", size=12.5)
    d.text(84.2, 47.2, "1번 논을 10 m 칸으로 나눈 속", size=12.5)
    d.text(98.8, 1.3, "벼 kg/10a, 위가 북쪽, 예시 자료", size=10, color=P["dim"], ha="right")


if __name__ == "__main__":
    print("칸의 평균", INSIDE.mean(), "변동계수 %.1f%%" % (INSIDE.std() / INSIDE.mean() * 100), "안쪽 절반", INSIDE[:5].mean(), "물꼬 쪽 절반", INSIDE[5:].mean(), "필지 평균", np.mean(FIELDS))
    diagram("18-ten-fields", draw, w=9.4, h=5.4)
