"""23장 2절과 5절: 띄울 때는 0번부터, 줄이거나 바꿀 때는 끝 번호부터 하나씩 간다 (light/dark PNG)."""
from _common import diagram


def row(d, y, title, forward):
    P = d.P
    d.text(27, y + 3.5, title, size=10.5, ha="right")
    for i in range(3):
        x = 31 + i * 24
        d.box(x, y, 16, 7, P["blue"])
        d.text(x + 8, y + 3.5, f"farm-db-{i}", size=10)
        if i < 2:
            if forward:
                d.arrow(x + 16.6, y + 3.5, x + 23.4, y + 3.5)
            else:
                d.arrow(x + 23.4, y + 3.5, x + 16.6, y + 3.5, color=P["violet"])


def draw(d):
    row(d, 13, "띄울 때", True)
    row(d, 2, "줄일 때, 판을 바꿀 때", False)


diagram("23-order", draw, w=9.5, h=2.4, ymax=23)
