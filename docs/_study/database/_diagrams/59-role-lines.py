"""59장 3절: 사람마다 권한을 이으면 선이 열둘, 사이에 역할을 끼우면 일곱 (light/dark PNG)."""
from _common import diagram

PEOPLE = ["지우", "서연", "봄 아르바이트"]
RIGHTS = ["orders 읽기, 상태 고치기", "order_item 읽기", "product 번호와 이름", "member 번호, 이름, 지역"]


def draw(d):
    P = d.P
    top = 27.4
    py = [top - 3.6 - i * 7.6 for i in range(3)]
    ry = [top - 1.4 - i * 6.6 for i in range(4)]

    def people(x):
        for y, s in zip(py, PEOPLE):
            d.box(x, y - 2.1, 13, 4.2, P["gray"])
            d.text(x + 6.5, y, s, size=9.5)

    def rights(x):
        for y, s in zip(ry, RIGHTS):
            d.box(x, y - 2.1, 21, 4.2, P["blue"])
            d.text(x + 10.5, y, s, size=9)

    # 왼쪽: 사람마다 하나씩
    d.text(1, 32.4, "사람마다 주면", size=11, ha="left")
    people(1)
    rights(25)
    for a in py:
        for b in ry:
            d.arrow(14.3, a, 24.7, b, color=P["edge"], lw=1.1)
    d.text(19.5, 1.6, "선 12개", size=10.5)

    d.ax.plot([48.4, 48.4], [0.6, 33.4], color=P["edge"], lw=1.0, ls=":", zorder=1)

    # 오른쪽: 역할 하나를 끼운다
    d.text(51, 32.4, "역할에 묶으면", size=11, ha="left")
    people(51)
    mid = (ry[0] + ry[-1]) / 2
    d.box(67.4, mid - 3.2, 6.4, 6.4, P["purple"])
    d.text(70.6, mid, "delivery\n_team", size=8.5)
    rights(78.4)
    for a in py:
        d.arrow(64.2, a, 67.3, mid + (a - mid) * 0.22, lw=1.5)
    for b in ry:
        d.arrow(73.9, mid + (b - mid) * 0.22, 78.3, b, lw=1.5)
    d.text(71.2, 1.6, "선 7개", size=10.5)


diagram("59-role-lines", draw, w=10, h=3.45, xmax=100, ymax=34.5)
