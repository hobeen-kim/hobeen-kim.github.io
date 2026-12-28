"""51장 2절: 차례로 했다면 누가 먼저였어야 하는지를 그은 화살표. 당직은 고리가 되고, 차례로 볼 수 있는 경우는 한 줄이다 (light/dark PNG)."""
from matplotlib.patches import Circle

from _common import diagram

R, Y = 4.6, 12.4   # 축 한 단위는 0.1인치다


def node(d, x, name, label):
    d.ax.add_patch(Circle((x, Y), R, facecolor=d.P["gray"], edgecolor=d.P["edge"], lw=1.4, zorder=3))
    d.text(x, Y, name, size=13)
    d.text(x, Y - R - 2.0, label, size=9.5, color=d.P["dim"])


def draw(d):
    P = d.P
    d.text(1, 28.8, "당직 둘이 함께 빠질 때: 고리", size=11, ha="left")
    node(d, 10, "A", "준호의 신청")
    node(d, 40, "B", "도윤의 신청")
    d.arrow(13.2, Y + 3.7, 36.8, Y + 3.7, color=P["orange"], rad=-0.28)
    d.text(25, Y + 9.6, "A가 먼저다\n(빠지기 전의 도윤을 보았다)", size=10)
    d.arrow(36.8, Y - 3.7, 13.2, Y - 3.7, color=P["orange"], rad=-0.28)
    d.text(25, Y - 9.4, "B가 먼저다\n(빠지기 전의 준호를 보았다)", size=10)

    d.text(56, 28.8, "B가 한 명을 보았을 때: 줄", size=11, ha="left")
    node(d, 65, "A", "준호의 신청")
    node(d, 92, "B", "도윤의 신청")
    d.arrow(70.0, Y, 87.0, Y)
    d.text(78.5, Y + 1.8, "A가 먼저다\n(빠진 뒤의 준호를\n보았다)", size=10, va="bottom")


diagram("51-who-first", draw, w=10, h=3.1, xmax=100, ymax=31)
