"""55장 2절: 주문 한 건이 프라이머리와 레플리카에서 거치는 일과, 세 방식이 손님에게 됐다고 답하는 때 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

H = 4.2            # 막대의 높이. 축 한 단위는 0.1인치다


def bar(d, x, y, w, s, fc):
    P = d.P
    d.ax.add_patch(Rectangle((x, y), w, H, facecolor=P[fc], edgecolor=P["edge"], lw=1.2, zorder=3))
    d.text(x + w / 2, y + H / 2, s, size=10)


def draw(d):
    P = d.P
    yp, yr = 15.2, 7.2
    d.text(15.4, yp + H / 2, "프라이머리", size=10.5, ha="right")
    d.text(15.4, yr + H / 2, "레플리카", size=10.5, ha="right")
    bar(d, 17.0, yp, 18.0, "제 로그에 적는다", "purple")
    bar(d, 40.0, yr, 17.0, "받아 적는다", "brown")
    bar(d, 57.0, yr, 17.0, "따라 한다", "blue")
    d.arrow(35.2, yp + 0.2, 39.7, yr + H - 0.2, color=P["edge"], lw=1.4)
    for x, y0, name, ko in ((35.0, yp + H, "비동기", "accent"), (57.0, yr + H, "반동기", "accent"), (74.0, yr + H, "동기(적용까지)", "accent")):
        top = 23.4
        d.ax.plot([x, x], [y0, top], color=P[ko], lw=1.6, ls=(0, (4, 3)), zorder=2)
        d.ax.plot([x], [top], marker="o", ms=9, color=P[ko], zorder=6)
        d.text(x, top + 2.3, name, size=10.5)
    d.text(15.4, 23.4, "\"됐다\"고 답하는 때", size=10.5, ha="right")
    d.arrow(17.0, 4.2, 88.0, 4.2, color=P["edge"], lw=1.2)
    d.text(90.0, 4.2, "시간", size=9.5, color=P["dim"], ha="left")
    d.text(26.0, 2.0, "여기서 죽으면 잃을 수 있다", size=9.5, color=P["dim"], ha="left")
    d.text(57.6, 2.0, "한 벌이 더 있다", size=9.5, color=P["dim"], ha="left")
    d.text(74.6, 2.0, "레플리카에도 보인다", size=9.5, color=P["dim"], ha="left")


diagram("55-when-done", draw, w=10, h=2.8, xmax=100, ymax=28)
