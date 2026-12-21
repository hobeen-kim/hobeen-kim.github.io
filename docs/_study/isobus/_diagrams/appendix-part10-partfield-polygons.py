"""부록 Part 10 D.37: 필지의 경계를 PLN과 LSG로 그리는 세 경우 (light/dark PNG)."""
from matplotlib.patches import Polygon

from _common import diagram

PW, PH = 31.4, 34.4
COLS = (1, 34.3, 67.6)


def panel(d, col, name, note):
    x = COLS[col]
    d.box(x, 1.2, PW, PH, d.P["chip"], lw=1.0, r=0.02)
    d.text(x + PW / 2, 32.9, name, size=12, weight="bold", color=d.P["accent"])
    d.text(x + PW / 2, 3.8, note, size=10, color=d.P["dim"])
    return x


def area(d, pts, fc, inner=False):
    d.ax.add_patch(Polygon(pts, closed=True, facecolor=fc, edgecolor=d.P["orange"] if inner else d.P["accent"],
                           lw=2.4, ls=(0, (4, 2)) if inner else "-", zorder=4 if inner else 3))


def draw(d):
    P = d.P

    # 길로 갈라진 두 조각
    x = panel(d, 0, "길로 갈라진 두 조각", "PLN 2개, 저마다 바깥 경계 1개")
    area(d, [(x + 4, 19.6), (x + 12, 20.6), (x + 20, 18.2), (x + 27.4, 18.8), (x + 27.4, 29.6), (x + 4, 29.6)], P["green"])
    area(d, [(x + 4, 7.2), (x + 27.4, 7.2), (x + 27.4, 15.6), (x + 20, 15.0), (x + 12, 17.4), (x + 4, 16.4)], P["green"])
    d.text(x + 15.7, 24.6, "북쪽", size=10.5)
    d.text(x + 15.7, 11.2, "남쪽", size=10.5)

    # 가운데를 빼놓은 땅
    x = panel(d, 1, "연못을 뺀 한 조각", "PLN 1개, 바깥 경계 1개와 안쪽 경계 1개")
    area(d, [(x + 4, 7.2), (x + 27.4, 7.2), (x + 27.4, 29.6), (x + 4, 29.6)], P["green"])
    area(d, [(x + 10.6, 13.4), (x + 15.6, 11.8), (x + 21.4, 14.2), (x + 20.6, 20.6), (x + 14.6, 22.6), (x + 10.0, 18.8)],
         P["blue"], inner=True)
    d.text(x + 15.6, 17.0, "연못", size=10.5)
    d.text(x + 15.7, 26.2, "밭", size=10.5)

    # 좁은 띠로 떨어진 세 조각
    x = panel(d, 2, "띠로 나뉜 세 조각", "PLN 3개, 저마다 바깥 경계 1개")
    for i in range(3):
        left = x + 4 + i * 8.2
        area(d, [(left, 7.2), (left + 7.0, 7.2), (left + 7.0, 29.6), (left, 29.6)], P["green"])
        d.text(left + 3.5, 18.4, "감자", size=10.5)


diagram("appendix-part10-partfield-polygons", draw, w=12, h=4.5, xmax=100, ymax=37)
