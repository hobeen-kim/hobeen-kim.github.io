"""06장 3절: 파이썬 바탕 이미지의 받는 크기 (light/dark PNG)."""
from _common import diagram

ROWS = [("python:3.14", 417.0), ("python:3.14-slim", 43.8), ("distroless python3", 22.6), ("python:3.14-alpine", 18.2)]


def draw(d):
    P = d.P
    ax = d.chart("받는 크기(MB, 압축된 채로)", "", rect=(0.19, 0.17, 0.76, 0.79), xlim=(0, 460))
    ys = range(len(ROWS), 0, -1)
    ax.barh(list(ys), [v for _, v in ROWS], height=0.56, color=[P["orange"]] + [P["accent"]] * 3)
    ax.set_yticks(list(ys), [n for n, _ in ROWS])
    ax.tick_params(axis="y", colors=P["text"], labelsize=11, length=0)
    ax.spines["left"].set_visible(False)
    for y, (_, v) in zip(ys, ROWS):
        ax.text(v + 6, y, f"{v:g}", va="center", fontsize=11, color=P["text"])


diagram("06-base-sizes", draw, w=10, h=3.6)
