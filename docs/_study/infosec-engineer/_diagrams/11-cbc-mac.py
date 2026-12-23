"""CH11 2절 CBC-MAC과 CMAC: 마지막 블록만 남기고, CMAC은 거기에 부분키를 섞는다 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11.4, 38
XS = [16, 43, 70]
P_Y, X_Y, E_Y, M_Y = 33, 24.6, 15.6, 4.6
BW, BH = 15, 5.6


def draw(d):
    P = d.P

    def node(x, y, label, color, w=BW, ec=None, lw=1.4):
        d.box(x - w / 2, y - BH / 2, w, BH, P[color], ec=P[ec] if ec else None, lw=lw)
        d.text(x, y, label, size=11.5)

    for i, x in enumerate(XS):
        node(x, P_Y, f"글 블록 {i + 1}", "green")
        node(x, E_Y, "암호화 E", "purple")
        if i == 0:
            d.arrow(x, P_Y - BH / 2 - 0.1, x, E_Y + BH / 2 + 0.2, color=P["edge"])
        else:
            d.arrow(x, P_Y - BH / 2 - 0.1, x, X_Y + 1.4, color=P["edge"])
            d.arrow(x, X_Y - 1.4, x, E_Y + BH / 2 + 0.2, color=P["edge"])
            d.xor(x, X_Y)
        if i < 2:  # 앞 블록의 결과가 다음 글 블록에 섞인다
            mid = x + 13.5
            d.path([(x + BW / 2 + 0.4, E_Y), (mid, E_Y), (mid, X_Y), (XS[i + 1] - 1.6, X_Y)], color=P["accent"])
    node(91, X_Y, "부분키\n(CMAC만)", "gray", w=13, ec="accent", lw=2.4)
    d.ax.plot([84.2, XS[2] + 4.6], [X_Y, X_Y], color=P["accent"], lw=1.8, ls="--", zorder=4)
    d.arrow(XS[2] + 4.6, X_Y, XS[2] + 1.4, X_Y, color=P["accent"])
    node(XS[2], M_Y, "MAC", "blue", ec="accent", lw=2.6)
    d.arrow(XS[2], E_Y - BH / 2 - 0.1, XS[2], M_Y + BH / 2 + 0.3, color=P["edge"])


diagram("11-cbc-mac", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
