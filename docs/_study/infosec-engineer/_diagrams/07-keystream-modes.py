"""CH7 3절 CFB, OFB, CTR 암호화: 블록 암호에 무엇을 넣는지만 다르다 (light/dark PNG)."""
from matplotlib.patches import Circle

from _common import diagram

W, YMAX = 12, 42.5
IN_Y, E_Y, X_Y, C_Y = 33, 24, 14, 4.6
PANELS = [("CFB", 1), ("OFB", 34.3), ("CTR", 67.6)]


def draw(d):
    P, ax = d.P, d.ax

    def node(x, y, s, color, w=8.8, h=5.2, size=11):
        d.box(x - w / 2, y - h / 2, w, h, P[color])
        d.text(x, y, s, size=size)

    def xor(x, y, r=1.35):
        ax.add_patch(Circle((x, y), r, facecolor=P["bg"], edgecolor=P["text"], lw=1.4, zorder=5))
        ax.plot([x - r, x + r], [y, y], color=P["text"], lw=1.4, zorder=6)
        ax.plot([x, x], [y - r, y + r], color=P["text"], lw=1.4, zorder=6)

    for name, left in PANELS:
        x1, x2 = left + 9.6, left + 25.8
        d.box(left, 0.8, 31.4, YMAX - 1.6, P["chip"])
        d.text(left + 15.7, YMAX - 3.6, name, size=13, weight="bold")
        for i, x in enumerate((x1, x2)):
            node(x, E_Y, "암호화 E", "purple")
            node(x, C_Y, f"암호문 {i + 1}", "blue")
            node(x - 5.9, X_Y, f"평문\n{i + 1}", "green", w=4.6, h=6)
            xor(x, X_Y)
            d.arrow(x - 3.5, X_Y, x - 1.35, X_Y, color=P["edge"])
            d.arrow(x, E_Y - 2.7, x, X_Y + 1.3, color=P["edge"])
            d.arrow(x, X_Y - 1.4, x, C_Y + 2.5, color=P["edge"])
            if i == 0 or name == "CTR":
                node(x, IN_Y, f"논스와\n번호 {i + 1}" if name == "CTR" else "초기화\n벡터", "gray", h=5.6)
                d.arrow(x, IN_Y - 2.9, x, E_Y + 2.5, color=P["accent"] if name == "CTR" else P["edge"])
        if name == "CTR":
            continue
        # 되먹임 선: CFB는 XOR을 지난 암호문에서, OFB는 XOR을 지나기 전의 출력에서 나온다
        turn, (sx, sy) = x1 + 6.2, (x1 + 4.7, C_Y) if name == "CFB" else (x1, 18.6)
        if name == "OFB":
            ax.plot([sx], [sy], "o", color=P["accent"], ms=5.5, zorder=6)
        ax.plot([sx, turn, turn, x2, x2], [sy, sy, IN_Y, IN_Y, IN_Y - 1], color=P["accent"], lw=1.8, zorder=4)
        d.arrow(x2, IN_Y - 0.5, x2, E_Y + 2.5)


diagram("07-keystream-modes", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
