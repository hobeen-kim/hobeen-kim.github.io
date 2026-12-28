"""27장 5절: 산 적이 있는 회원과 종류를 모두 짝지은 칸에서 빠진 쌍을 찾아, 빠진 것이 없는 회원만 남기는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, cell, diagram

KINDS = ("모종", "비료", "도구")
BOUGHT = [("1041 언덕농원", "OO."), ("1042 민지네 농장", "OOO"), ("1043 초록영농조합", "OO."),
          ("1044 햇살농협", "OO."), ("1046 바람골농장", "O..")]


def draw(d):
    P = d.P
    x0, name_w, w, top = 1, 20, 12, 22.6
    d.text(x0, top + 1.4, "회원 × 종류: 모두 샀다면 있어야 할 15쌍", size=10.5, ha="left")
    cell(d, x0, top - ROW_H, name_w, "회원", P["gray"], size=9.5)
    for c, kind in enumerate(KINDS):
        cell(d, x0 + name_w + c * w, top - ROW_H, w, kind, P["gray"], size=9.5)
    for r, (name, marks) in enumerate(BOUGHT):
        y = top - ROW_H * (r + 2)
        full = marks == "OOO"
        cell(d, x0, y, name_w, name, P["blue"] if full else P["bg"], color=None if full else P["dim"])
        for c, m in enumerate(marks):
            hit = m == "O"
            cell(d, x0 + name_w + c * w, y, w, "샀다" if hit else "빠졌다", P["blue"] if hit else P["bg"],
                 color=None if hit else P["orange"])
        if full:
            end = x0 + name_w + 3 * w
            d.ax.add_patch(Rectangle((x0, y), name_w + 3 * w, ROW_H, facecolor="none",
                                     edgecolor=P["accent"], linewidth=2.6, zorder=6))
            d.arrow(end + 0.6, y + ROW_H / 2, end + 8.4, y + ROW_H / 2)
            d.text(end + 9.4, y + ROW_H / 2 - 0.1, "나눈 몫: 1042", size=10.5, color=P["accent"], ha="left")


diagram("27-division", draw, w=8.2, h=2.6, xmax=82, ymax=26)
