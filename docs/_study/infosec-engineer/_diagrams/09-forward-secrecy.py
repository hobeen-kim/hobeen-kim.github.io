"""CH9 5절 순방향 비밀성: 서버의 개인키가 샌 뒤 녹음해 둔 지난 통신이 열리는가 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11, 40
XS = [35, 53, 71]
LEAK = 91
BW, BH = 14.5, 6.6
ROWS = [(24.5, "세션 키를 서버의\n공개키로 보낸다", "열린다"), (6.5, "통신마다 새로\n디피-헬먼을 한다", "열리지\n않는다")]


def draw(d):
    P, ax = d.P, d.ax
    for x, name in zip(XS, ("1월의 통신", "2월의 통신", "3월의 통신")):
        d.text(x, 37.4, name, size=11.5)
    d.text(LEAK, 37.4, "4월", size=11.5)
    for y, way, result in ROWS:
        opened = result == "열린다"
        d.text(12.5, y, way, size=11.5)
        for x in XS:
            d.box(x - BW / 2, y - BH / 2, BW, BH, P["brown"] if opened else P["green"],
                  ec=P["orange"] if opened else P["accent"], lw=2.2)
            d.text(x, y, result, size=11.5)
        d.box(LEAK - 7.5, y - BH / 2, 15, BH, P["brown"])
        d.text(LEAK, y, "개인키가\n샌다", size=11.5)
    y = ROWS[0][0]
    rail = y + 8.2
    ax.plot([LEAK, LEAK, XS[0]], [y + BH / 2, rail, rail], color=P["orange"], lw=1.8, zorder=4)
    for x in XS:
        d.arrow(x, rail, x, y + BH / 2, color=P["orange"])
    ax.plot([2, 98], [15.8, 15.8], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)


diagram("09-forward-secrecy", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
