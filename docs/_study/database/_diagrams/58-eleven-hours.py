"""58장 1절: 새벽 4시의 백업과 오후 3시 10분의 사고 사이에 있었던 일, 그 하루를 적은 바이너리 로그 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

T0, T1, X0, X1 = 4 * 60, 15 * 60 + 10, 15, 86


def at(h, m):
    return X0 + (X1 - X0) * (h * 60 + m - T0) / (T1 - T0)


def draw(d):
    P = d.P
    y = 17.0
    d.arrow(5, y, 97, y, color=P["edge"], lw=1.6)
    for h, m, s in ((9, 40, "달빛농원\n가입"), (11, 5, "들꽃마을\n이메일"), (14, 20, "달빛농원\n주문")):
        x = at(h, m)
        d.ax.plot([x], [y], marker="o", ms=8, color=P["accent"], zorder=6)
        d.text(x, y + 4.4, s, size=10)
        d.text(x, y - 2.4, f"{h}:{m:02d}", size=9, color=P["dim"])
    d.box(X0 - 6, y + 2.0, 12, 5.0, P["green"])
    d.text(X0, y + 4.5, "백업", size=10.5)
    d.ax.plot([X0], [y], marker="o", ms=8, color=P["accent"], zorder=6)
    d.text(X0, y - 2.4, "4:00", size=9, color=P["dim"])
    d.ax.plot([X1, X1], [3.0, y + 1.6], color=P["orange"], lw=2.2, zorder=5)
    d.text(X1 + 5.2, y + 4.4, "회원이\n비워진다", size=10, color=P["orange"])
    d.text(X1 + 4.0, y - 2.4, "15:10", size=9, color=P["orange"])

    ly, lh = 4.0, 4.8
    d.ax.add_patch(Rectangle((X0, ly), X1 - X0, lh, facecolor=P["brown"], edgecolor=P["accent"], lw=1.8, zorder=3))
    d.text((X0 + X1) / 2, ly + lh / 2, "바이너리 로그: 여기까지 이어 붙이면 오후 3시 9분이 된다", size=10.5)
    d.ax.add_patch(Rectangle((X1, ly), 11, lh, facecolor=P["bg"], edgecolor=P["edge"], lw=1.1, ls=(0, (3, 3)), zorder=2))
    d.text(X1 + 5.5, ly + lh / 2, "따라 하지\n않는다", size=9, color=P["dim"])


diagram("58-eleven-hours", draw, w=10, h=2.6, xmax=100, ymax=26)
