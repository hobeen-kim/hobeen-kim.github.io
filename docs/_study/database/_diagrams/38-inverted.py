"""38장 2절: 글마다 낱말이 든 것을 뒤집어, 조각마다 글의 번호를 적는다. 상담 네 건만 놓고 그렸다."""
from matplotlib.patches import Rectangle

from _common import diagram, table

DOCS = [("3", "모종이 축 처져요"), ("100", "모종에 진딧물 약을 쳐도 되나요"),
        ("150", "새순에 붙은 게 진딧물인가요"), ("300", "진딧물을 없애고 싶어요")]
WORDS = [("모종", "3, 100"), ("진딧", "100, 150, 300"), ("딧물", "100, 150, 300"),
         ("물을", "300"), ("물인", "150"), ("…", "…")]


def frame(d, x, y, w, h):
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor="none", edgecolor=d.P["accent"], linewidth=2.4, zorder=6))


def draw(d):
    P = d.P
    table(d, 1, 24.0, "consult: 글마다 낱말", ("id", "question"), DOCS, (6, 29), dim=(0,))
    wy = table(d, 63, 27.5, "뒤집은 것: 조각마다 글", ("조각", "글의 번호"), WORDS, (9, 24), fill="green", dim=(5,))
    d.arrow(37.5, 15.2, 61.8, 15.2, color=P["edge"], lw=1.6)
    d.text(49.6, 17.0, "두 글자씩 잘라 뒤집는다", size=10, color=P["dim"])
    frame(d, 63, wy[2] - 1.75, 33, 7.0)
    d.box(37.5, 2.2, 22, 4.6, P["gray"], ec=P["accent"], lw=2.2)
    d.text(48.5, 4.5, '"진딧물"을 찾으면', size=10.5)
    d.arrow(55.0, 7.2, 62.6, wy[2] - 0.4, lw=2.4)


diagram("38-inverted", draw, w=9.8, h=3.05, xmax=98, ymax=30.5)
