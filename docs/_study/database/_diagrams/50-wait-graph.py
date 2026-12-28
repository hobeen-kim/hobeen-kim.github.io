"""50장 2절: 대기 그래프. 반대 순서로 잠그면 화살표가 고리가 되고, 같은 순서로 잠그면 줄이 되는 모습 (light/dark PNG)."""
from matplotlib.patches import Circle

from _common import diagram

R, Y = 4.6, 11.0   # 축 한 단위는 0.1인치다


def node(d, x, name, label):
    d.ax.add_patch(Circle((x, Y), R, facecolor=d.P["gray"], edgecolor=d.P["edge"], lw=1.4, zorder=3))
    d.text(x, Y, name, size=13)
    d.text(x, Y - R - 2.0, label, size=9.5, color=d.P["dim"])


def draw(d):
    P = d.P
    d.text(1, 26.4, "반대 순서로 잠글 때: 고리", size=11, ha="left")
    node(d, 10, "A", "민지네 농장")
    node(d, 38, "B", "초록영농조합")
    d.arrow(13.2, Y + 3.7, 34.8, Y + 3.7, color=P["orange"], rad=-0.28)
    d.text(24, Y + 9.0, "퇴비를 기다린다", size=10)
    d.arrow(34.8, Y - 3.7, 13.2, Y - 3.7, color=P["orange"], rad=-0.28)
    d.text(24, Y - 9.2, "토마토 모종을 기다린다", size=10)

    d.text(53, 26.4, "같은 순서로 잠글 때: 줄", size=11, ha="left")
    node(d, 62, "A", "민지네 농장")
    node(d, 90, "B", "초록영농조합")
    d.arrow(85.0, Y, 67.0, Y)
    d.text(76, Y + 2.2, "토마토 모종을\n기다린다", size=10, va="bottom")


diagram("50-wait-graph", draw, w=10, h=2.8, xmax=100, ymax=28)
