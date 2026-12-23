"""CH7 2절 CBC 암호화: 앞 암호문을 다음 평문에 XOR한다 (light/dark PNG)."""
from matplotlib.patches import Circle

from _common import diagram

W, YMAX = 10.6, 39
XS = [33, 60, 87]
P_Y, X_Y, E_Y, C_Y = 33.5, 25.5, 16.5, 5.5
BW, BH = 15, 5.6


def draw(d):
    P, ax = d.P, d.ax

    def node(x, y, s, color, w=BW, h=BH):
        d.box(x - w / 2, y - h / 2, w, h, P[color])
        d.text(x, y, s, size=11.5)

    def xor(x, y, r=1.5):
        ax.add_patch(Circle((x, y), r, facecolor=P["bg"], edgecolor=P["text"], lw=1.4, zorder=5))
        ax.plot([x - r, x + r], [y, y], color=P["text"], lw=1.4, zorder=6)
        ax.plot([x, x], [y - r, y + r], color=P["text"], lw=1.4, zorder=6)

    node(8.5, X_Y, "초기화 벡터", "gray", w=14)
    d.arrow(15.8, X_Y, XS[0] - 1.6, X_Y)
    for i, x in enumerate(XS):
        node(x, P_Y, f"평문 {i + 1}", "green")
        node(x, E_Y, "암호화 E", "purple")
        node(x, C_Y, f"암호문 {i + 1}", "blue")
        xor(x, X_Y)
        d.arrow(x, P_Y - BH / 2, x, X_Y + 1.4, color=P["edge"])
        d.arrow(x, X_Y - 1.5, x, E_Y + BH / 2, color=P["edge"])
        d.arrow(x, E_Y - BH / 2, x, C_Y + BH / 2 - 0.1, color=P["edge"])
        if i < 2:  # 암호문이 오른쪽 위로 올라가 다음 평문과 만난다
            mid = x + 13
            ax.plot([x + BW / 2 + 0.4, mid, mid], [C_Y, C_Y, X_Y], color=P["accent"], lw=1.8, zorder=4)
            d.arrow(mid - 0.15, X_Y, XS[i + 1] - 1.6, X_Y)


diagram("07-cbc-chain", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
