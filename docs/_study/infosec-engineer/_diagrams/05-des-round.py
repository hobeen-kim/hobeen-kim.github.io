"""CH5 4절 DES 한 라운드: 함수 F의 확장, 키 섞기, S박스, 순열 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11.6, 62
XL, XF = 12.5, 62                    # 왼쪽 절반의 줄, F의 가운데 줄
TOP, E_Y, K_Y, S_Y, P_Y, X_Y, END = 57, 46.5, 37.5, 28, 18, 10.5, 3.6


def draw(d):
    P, ax = d.P, d.ax

    def node(x, y, s, color, w, h=5.4, ec=None, size=11):
        d.box(x - w / 2, y - h / 2, w, h, P[color], ec=ec, lw=2.4 if ec else 1.4)
        d.text(x, y, s, size=size)

    d.box(27, 13.8, 71.6, 37.4, P["chip"])
    d.text(30, 48.6, "F", size=13, weight="bold")
    node(XL, TOP, "왼쪽 32비트", "green", 20)
    node(XF, TOP, "오른쪽 32비트", "green", 22)
    node(XF, E_Y, "확장 E: 32비트를 48비트로", "purple", 34)
    node(88, K_Y, "라운드 키 48비트", "gray", 19, size=10)
    d.xor(XF, K_Y)
    for i in range(8):
        x = 33.4 + 8.17 * i
        node(x, S_Y, f"S{i + 1}\n6 → 4", "purple", 7, h=7, ec=P["accent"], size=10)
        d.path([(x, 33.8), (x, S_Y + 3.6)], color=P["edge"], lw=1.4)
        d.path([(x, S_Y - 3.6), (x, 22.6)], color=P["edge"], lw=1.4, head=False)
    for y in (33.8, 22.6):
        ax.plot([33.4, 33.4 + 8.17 * 7], [y, y], color=P["edge"], lw=1.4, zorder=3)
    node(XF, P_Y, "순열 P: 32비트의 자리 섞기", "purple", 34)
    node(XL, END, "새 오른쪽 32비트", "blue", 22)
    d.path([(XF, TOP - 2.8), (XF, E_Y + 2.8)], color=P["edge"])
    d.path([(XF, E_Y - 2.8), (XF, K_Y + 1.6)], color=P["edge"])
    d.path([(78.4, K_Y), (XF + 1.5, K_Y)], color=P["edge"])
    d.path([(XF, K_Y - 1.6), (XF, 33.8)], color=P["edge"], head=False)
    d.path([(XF, 22.6), (XF, P_Y + 2.8)], color=P["edge"])
    d.path([(XF, P_Y - 2.8), (XF, X_Y), (XL + 1.5, X_Y)], color=P["edge"])
    d.path([(XL, TOP - 2.8), (XL, X_Y + 1.6)], color=P["edge"])
    d.xor(XL, X_Y)
    d.path([(XL, X_Y - 1.6), (XL, END + 2.8)], color=P["edge"])
    d.text(XF + 2.2, 41.9, "48비트", size=9.5, color=P["dim"], ha="left")
    d.text(40, X_Y - 2, "32비트", size=9.5, color=P["dim"])


diagram("05-des-round", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
