"""가상 머신은 커널을 하나씩 갖고, 컨테이너는 노드의 커널 하나를 함께 쓴다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.text(23.5, 35.4, "가상 머신", size=12.5, weight="bold")
    d.box(2, 2, 43, 30.6, P["gray"])
    d.text(23.5, 4.8, "서버 한 대", size=10.4)
    for x in (4.5, 18, 31.5):
        d.box(x, 8.2, 11, 22, P["bg"])
        d.box(x + 1.2, 20.4, 8.6, 7.6, P["blue"])
        d.text(x + 5.5, 24.2, "앱", size=10.6)
        d.box(x + 1.2, 10.2, 8.6, 7.6, P["purple"])
        d.text(x + 5.5, 14.0, "커널", size=10.6)

    d.ax.plot([50, 50], [2, 36.6], color=P["edge"], lw=1, ls=(0, (4, 4)))

    d.text(76.5, 35.4, "컨테이너", size=12.5, weight="bold")
    d.box(55, 2, 43, 30.6, P["gray"])
    d.text(76.5, 4.8, "노드 한 대", size=10.4)
    for x in (57.5, 71, 84.5):
        d.box(x, 19.2, 11, 11, P["bg"])
        d.box(x + 1.2, 20.4, 8.6, 7.6, P["blue"])
        d.text(x + 5.5, 24.2, "앱", size=10.6)
        d.arrow(x + 5.5, 19.0, x + 5.5, 16.6)
    d.box(57.5, 8.8, 38, 7.4, P["purple"])
    d.text(76.5, 12.5, "커널 하나를 모두가 함께 쓴다", size=10.6)


diagram("16-shared-kernel", draw, w=10.2, h=3.8, ymax=38)
