"""4장 4절: 컬럼 이름을 바꾸면 뷰가 옛 이름을 찾다 깨지고, 뷰의 정의를 고치면 송장 프로그램은 그대로 돈다 (light/dark PNG)."""
from _common import cell, diagram


def row(d, y, label, inner, broken):
    P = d.P
    d.text(1, y + 9.6, label, size=10.5, ha="left", color=P["dim"])
    d.box(1, y, 19, 7, P["gray"], lw=1.0)
    d.text(10.5, y + 3.4, "송장 프로그램", size=10)
    d.arrow(20.6, y + 3.5, 32.4, y + 3.5, lw=1.7)
    d.text(26.2, y + 5.4, "region", size=9.5)

    d.box(33, y - 1, 30, 9, P["purple"], lw=1.0)
    d.text(48, y + 5.8, "뷰 delivery_member", size=10)
    cell(d, 35, y + 0.2, 26, inner, P["bg"], size=9.5)

    color = P["orange"] if broken else None
    d.arrow(63.6, y + 3.5, 76.4, y + 3.5, color=color, lw=1.7, ls="--" if broken else "-")
    d.text(69.8, y + 5.4, "region" if broken else "province", size=9.5, color=color)
    if broken:
        d.text(69.8, y + 1.5, "그런 컬럼이 없다", size=9, color=color)

    d.box(77, y - 1, 22, 9, P["chip"], lw=1.0)
    d.text(88, y + 5.8, "member", size=10)
    cell(d, 80, y + 0.2, 16, "province", P["blue"], size=9.5)


def draw(d):
    row(d, 17.4, "이름을 바꾼 직후", "region", True)
    row(d, 2, "뷰의 정의를 고친 뒤", "province AS region", False)


diagram("04-view-rename", draw, w=10, h=2.9, xmax=100, ymax=29)
