"""부록 Part 10 8.7: 트랙터와 끄는 작업기의 기준점(DRP, CRP, NRP, ERP)과 거리 (light/dark PNG)."""
from matplotlib.patches import Circle

from _common import diagram

# 두 그림이 함께 쓰는 앞뒤 위치. 앞쪽이 오른쪽이다
ERP, IDRP, CRP, TDRP, NRP = 17, 33, 48, 61, 74


def dot(d, x, y, label, color, lx=1.5, ly=2.1, ha="left"):
    d.ax.add_patch(Circle((x, y), 0.85, facecolor=color, edgecolor=d.P["bg"], lw=1.2, zorder=8))
    d.text(x + lx, y + ly, label, size=10.2, weight="bold", color=color, ha=ha)


def dotted(d, x1, y1, x2, y2):
    d.ax.plot([x1, x2], [y1, y2], color=d.P["dim"], lw=0.9, ls=(0, (2, 3)), zorder=2)


def wheel(d, x, y, w, h):
    d.box(x - w / 2, y - h / 2, w, h, d.P["gray"], lw=1.1, r=0.02)


def tyre(d, x, y, r):
    d.ax.add_patch(Circle((x, y), r, facecolor=d.P["gray"], edgecolor=d.P["edge"], lw=1.3, zorder=3))


def line(d, x1, y1, x2, y2, lw=3.0):
    d.ax.plot([x1, x2], [y1, y2], color=d.P["edge"], lw=lw, zorder=2)


def axes(d, x, y, down):
    """축의 방향. 위에서 보면 아래쪽이 y, 옆에서 보면 아래쪽이 z다."""
    d.arrow(x, y, x + 7, y, color=d.P["accent"], lw=1.6)
    d.arrow(x, y, x, y - 6, color=d.P["accent"], lw=1.6)
    d.text(x + 8.2, y, "x", size=10.5, color=d.P["accent"])
    d.text(x, y - 7.2, down, size=10.5, color=d.P["accent"])


def draw(d):
    P = d.P
    c = 45.0      # 위에서 본 그림의 가운데 선
    row = 28.0    # 앞뒤 거리를 적은 줄
    ground = 1.6  # 옆에서 본 그림의 땅

    # 위에서 본 모습
    d.text(1.5, 58.2, "위에서 본 모습", size=10.5, color=P["dim"], ha="left")
    axes(d, 91, 56, "y")
    d.ax.plot([ERP, 90], [c, c], color=P["dim"], lw=0.8, ls=(0, (6, 3, 1, 3)), zorder=2)
    for side in (1, -1):
        wheel(d, IDRP, c + side * 6.6, 6, 2.4)
        wheel(d, TDRP, c + side * 7.2, 8, 3)
        wheel(d, 84, c + side * 6.6, 5.4, 2.2)
    line(d, IDRP, c - 5.4, IDRP, c + 5.4, 2.4)
    line(d, TDRP, c - 5.7, TDRP, c + 5.7, 2.4)
    line(d, 84, c - 5.5, 84, c + 5.5, 2)
    line(d, ERP, c, 27, c)
    line(d, 40, c, CRP, c)
    d.box(26.5, c - 3.6, 13.5, 7.2, P["green"], lw=1.3, r=0.02)
    d.box(ERP - 0.9, c - 11, 1.8, 22, P["green"], lw=1.3, r=0.01)
    d.box(57.5, c - 4.6, 30.5, 9.2, P["blue"], lw=1.3, r=0.02)
    d.text(IDRP, c + 10, "작업기", size=10.5)
    d.text(72.5, c + 10.6, "트랙터", size=10.5)

    dot(d, ERP, c, "ERP", P["orange"], lx=1.7)
    dot(d, IDRP, c, "DRP", P["accent"], lx=1.2)
    dot(d, CRP, c, "CRP", P["text"], lx=0, ly=2.4, ha="center")
    dot(d, TDRP, c, "DRP", P["accent"], lx=1.2)
    dot(d, NRP, c - 3.2, "NRP", P["violet"], lx=-1.5, ly=0, ha="right")
    # NRP_Y: 가운데 선에서 오른쪽(그림의 아래)으로 잰다
    dotted(d, NRP, c - 3.2, 78.5, c - 3.2)
    d.arrow(77.5, c, 77.5, c - 3.6, color=P["orange"], lw=1.7)
    d.text(78.7, c - 1.7, "NRP_Y", size=9.2, color=P["orange"], ha="left")
    # 작업 폭
    d.arrow(11.5, c, 11.5, c + 11.3, color=P["dim"], lw=1.3)
    d.arrow(11.5, c, 11.5, c - 11.3, color=P["dim"], lw=1.3)
    d.text(6.2, c, "작업 폭", size=9.8, color=P["dim"])

    # 앞뒤 거리. 모두 자기 장치의 DRP에서 출발한다
    for x, top, bottom in ((ERP, c - 1, 11.2), (IDRP, c - 1, 6), (CRP, c - 1, 4.4), (TDRP, c - 1, 7.6),
                           (NRP, c - 4, 22.3)):
        dotted(d, x, top, x, bottom)
    for x1, x2, label in ((IDRP, ERP, "ERP_X"), (IDRP, CRP, "CRP_X(작업기)"), (TDRP, CRP, "CRP_X(트랙터)"),
                          (TDRP, NRP, "NRP_X")):
        d.arrow(x1, row, x2, row, color=P["orange"], lw=1.7)
        d.text((x1 + x2) / 2, row + 1.9, label, size=9.2, color=P["orange"])

    # 옆에서 본 모습
    d.text(1.5, 23, "옆에서 본 모습", size=10.5, color=P["dim"], ha="left")
    axes(d, 91, 13.5, "z")
    line(d, 1.5, ground, 98.5, ground, 1.6)
    d.box(26.5, 9.1, 13.5, 8, P["green"], lw=1.3, r=0.02)
    line(d, ERP, 11.2, 27, 11.2)
    line(d, 36, 7, CRP, 4.4)
    line(d, CRP, 4.4, 57, 6)
    d.box(66, 7.6, 22, 6.4, P["blue"], lw=1.3, r=0.02)
    d.box(60, 10.6, 16, 10, P["blue"], lw=1.3, r=0.02)
    tyre(d, IDRP, ground + 4.4, 4.4)
    tyre(d, TDRP, ground + 6, 6)
    tyre(d, 84, ground + 4, 4)

    dot(d, ERP, 11.2, "ERP", P["orange"], lx=1.4, ly=1.8)
    dot(d, IDRP, 6, "DRP", P["accent"], lx=1.2, ly=1.4)
    dot(d, CRP, 4.4, "CRP", P["text"], lx=1.2, ly=2.6)
    dot(d, TDRP, 7.6, "DRP", P["accent"], lx=1.2, ly=1.6)
    dot(d, NRP, 21.5, "NRP", P["violet"], lx=1.6, ly=0.8)
    # NRP_Z: 트랙터의 DRP 높이에서 위로 잰다
    dotted(d, TDRP, 7.6, 80, 7.6)
    d.arrow(NRP, 7.6, NRP, 20.8, color=P["orange"], lw=1.7)
    d.text(NRP - 1, 15.4, "NRP_Z", size=9.2, color=P["orange"], ha="right")
    # ERP_Z: 작업기의 DRP 높이에서 위로 잰다
    dotted(d, ERP - 4, 6, IDRP, 6)
    dotted(d, ERP - 4, 11.2, ERP, 11.2)
    d.arrow(ERP - 3, 6, ERP - 3, 11.2, color=P["orange"], lw=1.7)
    d.text(ERP - 4, 8.6, "ERP_Z", size=9.2, color=P["orange"], ha="right")


diagram("appendix-part10-geometry", draw, w=12, h=7.2, xmax=100, ymax=60)
