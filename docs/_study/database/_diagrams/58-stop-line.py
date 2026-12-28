"""58장 3절: 로그에 이어진 트랜잭션 다섯과 멈출 자리 1500 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

BLOCKS = (("158", "달빛농원\n가입", 14), ("506", "들꽃마을\n이메일", 14), ("894", "주문\n20419번", 19), ("1500", "회원을\n모두 지운다", 23), ("2167", "솔숲농장\n가입", 14))


def draw(d):
    P = d.P
    y, h, x = 8.6, 6.6, 6.0
    for i, (pos, s, w) in enumerate(BLOCKS):
        bad, after = i == 3, i == 4
        d.ax.add_patch(Rectangle((x, y), w, h, facecolor=P["brown"] if i < 3 else P["bg"],
                                 edgecolor=P["orange"] if bad else P["edge"], lw=2.2 if bad else 1.1,
                                 ls=(0, (3, 3)) if after else "-", zorder=4 if bad else 3))
        d.text(x + w * (0.36 if bad else 0.5), y + h / 2, s, size=10, color=P["orange"] if bad else P["dim"] if after else None)
        if bad:
            stop = x
            dx = x + w * 0.76
            d.ax.plot([dx, dx], [y, y + h], color=P["orange"], lw=1.4, ls=(0, (2, 2)), zorder=5)
            d.text(dx, y - 1.9, "1731", size=9.5, color=P["orange"])
            d.text(dx, y - 4.6, "안쪽을 적으면\n끝까지 지우고 선다", size=9, color=P["dim"])
        d.text(x, y - 1.9, pos, size=9.5, color=P["accent"] if bad else P["dim"])
        x += w
    d.ax.plot([stop, stop], [y - 0.8, y + h + 4.6], color=P["accent"], lw=2.6, zorder=6)
    d.arrow(6.0, y + h + 2.6, stop - 0.4, y + h + 2.6, color=P["accent"], lw=1.8)
    d.text(29.5, y + h + 4.6, "다시 한다", size=10.5)
    d.text(stop + 1.6, y + h + 3.4, "여기서 멈춘다", size=10.5, color=P["accent"], ha="left")


diagram("58-stop-line", draw, w=10, h=2.2, xmax=100, ymax=22)
