"""56장 5절: 한 서버 안의 조각, 서버마다 한 벌씩인 전체, 서버마다 다른 조각 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram


def server(d, x, y, w, h, name, pieces):
    """서버 하나와 그 안에 든 테이블의 조각들."""
    P = d.P
    d.box(x, y, w, h, P["purple"], lw=1.2)
    d.text(x + w / 2, y + h - 2.2, name, size=9.5)
    pw = 3.7
    gap = 0.6
    left = x + (w - len(pieces) * pw - (len(pieces) - 1) * gap) / 2
    for i, p in enumerate(pieces):
        d.ax.add_patch(Rectangle((left + i * (pw + gap), y + 1.3), pw, 4.4, facecolor=P["blue"], edgecolor=P["edge"],
                                 lw=1.0, zorder=3))
        d.text(left + i * (pw + gap) + pw / 2, y + 3.4, p, size=10)


def draw(d):
    P = d.P
    for x, title in ((1, "파티셔닝"), (34.3, "복제"), (67.6, "샤딩")):
        d.box(x, 1, 31.4, 29.4, P["chip"], lw=1.0)
        d.ax.patches[-1].set_zorder(0.1)
        d.text(x + 15.7, 27.2, title, size=11.5)

    server(d, 6.2, 11.4, 21, 9.4, "서버", ("1", "2", "3"))

    server(d, 39.5, 15.4, 21, 9.4, "프라이머리", ("1", "2", "3"))
    server(d, 35.3, 2.4, 14.4, 9.4, "레플리카", ("1", "2", "3"))
    server(d, 50.3, 2.4, 14.4, 9.4, "레플리카", ("1", "2", "3"))
    d.arrow(46, 15.2, 43.4, 12.0)
    d.arrow(54, 15.2, 56.6, 12.0)

    for i in range(3):
        server(d, 68.8 + i * 9.8, 11.4, 9.4, 9.4, f"서버 {i + 1}", (str(i + 1),))


diagram("56-three-ways", draw, w=10, h=3.15, xmax=100, ymax=31.5)
