"""12장 4절: 이메일을 비운 두 사람을 빈 글자로 저장할 때와 NULL로 저장할 때 (light/dark PNG)."""
from _common import ROW_H, cell, diagram

PEOPLE = ["첫 사람", "둘째 사람"]


def panel(d, x, title, value, blocked):
    P, top = d.P, 17.0
    d.text(x, 22.4, title, size=10.5, ha="left")
    tx = x + 24
    d.text(tx, top + 1.4, "member", size=10.5, ha="left")
    cell(d, tx, top - ROW_H, 12, "name", P["gray"], size=9.5)
    cell(d, tx + 12, top - ROW_H, 9, "email", P["gray"], size=9.5)
    for i, who in enumerate(PEOPLE):
        y = top - ROW_H - 1.2 - (ROW_H + 2.6) * i - ROW_H
        mid = y + ROW_H / 2
        d.box(x, y - 0.5, 11, ROW_H + 1.0, P["gray"])
        d.text(x + 5.5, mid - 0.1, who, size=10)
        bad = blocked and i == 1
        color = P["orange"] if bad else None
        d.arrow(x + 11.6, mid, tx - 0.5, mid, color=color, lw=1.8)
        d.text(x + 17.3, mid + 1.7, value, size=10, color=color)
        if bad:
            cell(d, tx, y, 21, "겹친다고 막힌다", P["bg"], color=P["orange"], ls=(0, (3, 3)))
        else:
            cell(d, tx, y, 12, who, P["blue"])
            cell(d, tx + 12, y, 9, value, P["bg" if value == "NULL" else "blue"])


def draw(d):
    panel(d, 1, "빈칸을 빈 글자로 저장하면", "빈 글자", True)
    panel(d, 54, "빈칸을 NULL로 저장하면", "NULL", False)


diagram("12-blank-email", draw, w=10, h=2.45, xmax=100, ymax=24.5)
