"""62장 3절: 번호 스무 개를 4로 나눈 나머지와 5로 나눈 나머지. 제자리에 남는 것은 넷뿐이다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

X0, CW, H = 17, 4.05, 4.2


def draw(d):
    P = d.P
    kind = {"stay": P["bg"], "new": P["green"], "old": P["brown"]}
    for label, y in (("회원 번호", 20.6), ("서버 넷일 때", 14.8), ("서버 다섯일 때", 9.0)):
        d.text(X0 - 1.4, y + H / 2, label, size=10, ha="right")
    for n in range(20):
        x = X0 + n * CW
        a, b = n % 4, n % 5
        k = "stay" if a == b else ("new" if b == 4 else "old")
        for y, s, fc in ((20.6, n, P["gray"]), (14.8, a, P["bg"]), (9.0, b, kind[k])):
            d.ax.add_patch(Rectangle((x, y), CW, H, facecolor=fc, edgecolor=P["edge"], lw=1.0, zorder=2))
            d.text(x + CW / 2, y + H / 2 - 0.1, str(s), size=10)
    d.ax.add_patch(Rectangle((X0, 9.0), CW * 4, H, facecolor="none", edgecolor=P["accent"], lw=2.4, zorder=4))
    # 색의 뜻
    for x, fc, ec, s in ((X0, P["bg"], P["accent"], "제자리 4"), (X0 + 17, P["green"], P["edge"], "새 서버로 4"),
                         (X0 + 37, P["brown"], P["edge"], "원래 있던 서버끼리 12")):
        d.ax.add_patch(Rectangle((x, 3.0), 2.6, 2.6, facecolor=fc, edgecolor=ec, lw=1.6 if ec == P["accent"] else 1.0))
        d.text(x + 3.6, 4.2, s, size=10, ha="left")


diagram("62-mod-move", draw, w=10, h=2.65, xmax=100, ymax=26.5)
