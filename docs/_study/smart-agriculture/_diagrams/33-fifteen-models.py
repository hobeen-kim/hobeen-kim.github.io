"""33장 4절: 앞의 해들만으로 2017~2026년을 맞혀 본 오차. 날씨와 연도로 만든 열다섯 모델과 평년값.

쌀 수확은 국가데이터처, 날씨는 NASA POWER(8월 11일~9월 30일). 본문의 코드와 같은 값을 쓴다.
"""
import itertools

import numpy as np

from _common import diagram

RICE = np.array([466, 520, 534, 483, 496, 473, 508, 520, 542, 539, 527, 524, 513, 483, 530, 518, 523, 514, 522, 524.])
DATA = {
    "연도": np.arange(2007, 2027.),
    "햇빛": np.array([13.19, 15.41, 15.92, 14.28, 14.71, 13.77, 16.45, 14.59, 16.55, 15.76, 16.27, 15.73, 14.77, 15.67, 14.15, 15.18, 15.73, 17.13, 15.44, 16.59]),
    "기온": np.array([22.85, 21.96, 21.6, 23.2, 21.56, 21.77, 22.82, 21.12, 22.2, 23.12, 21.46, 22.68, 22.76, 22.57, 22.37, 22.11, 23.81, 25.85, 24.39, 23.21]),
    "비": np.array([560, 211, 182, 606, 202, 600, 153, 306, 112, 204, 296, 401, 272, 309, 405, 242, 349, 291, 368, 273.]),
}


def fit(X, y, new):
    m, s = X.mean(0), X.std(0)
    b = np.linalg.lstsq(np.c_[np.ones(len(X)), (X - m) / s], y, rcond=None)[0]
    return (np.c_[np.ones(len(new)), (new - m) / s] @ b)[0]


def rmse(p):
    return float(np.sqrt(np.mean((RICE[10:] - np.array(p)) ** 2)))


NORMAL = rmse([np.sort(RICE[i - 5:i])[1:4].mean() for i in range(10, 20)])
MODELS = []
for k in range(1, 5):
    for names in itertools.combinations(DATA, k):
        X = np.column_stack([DATA[n] for n in names])
        MODELS.append((rmse([fit(X[:i], RICE[:i], X[[i]]) for i in range(10, 20)]), ", ".join(names)))
MODELS.sort()


def draw(d):
    P = d.P
    ax = d.chart("2017~2026년을 맞혀 본 오차(kg/10a)", "", rect=(0.215, 0.105, 0.735, 0.83), xlim=(0, 25), ylim=(14.7, -0.9),
                 xticks=[0, 5, 10, 15, 20, 25], yticks=[])
    for i, (e, name) in enumerate(MODELS):
        ax.plot([0, e], [i, i], color=P["edge"], lw=1.0, alpha=0.55, zorder=2)
        ax.plot([e], [i], "o", ms=9.5, color=P["orange"], zorder=4)
        ax.text(-0.35, i, name, color=P["text"], fontsize=10.5, ha="right", va="center", clip_on=False)
        ax.text(e + 0.45, i, f"{e:.1f}", color=P["text"], fontsize=10.5, ha="left", va="center")
    ax.axvline(NORMAL, color=P["accent"], lw=2.6, zorder=3)
    ax.text(NORMAL, -1.15, f"평년값 {NORMAL:.1f}", color=P["accent"], fontsize=12, ha="center", va="bottom")


if __name__ == "__main__":
    print(f"평년값 {NORMAL:.1f}, 가장 나은 모델 {MODELS[0]}, 가장 못한 모델 {MODELS[-1]}")
    diagram("33-fifteen-models", draw, w=9.6, h=5.6)
