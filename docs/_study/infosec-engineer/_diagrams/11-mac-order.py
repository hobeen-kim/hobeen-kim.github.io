"""CH11 5절 암호화와 MAC의 순서 세 가지 (light/dark PNG)."""
from _common import diagram

W, YMAX = 13, 42
BW, BH = 11.5, 5.4
Y = [32.4, 24, 15.6, 6.6]          # 글, 첫째 일, 둘째 일, 보내는 것
PANELS = ["암호화한 뒤 MAC", "MAC을 붙인 뒤 암호화", "따로따로"]


def draw(d):
    P = d.P

    def node(x, y, label, color, w=BW, ec=None, lw=1.4):
        d.box(x - w / 2, y - BH / 2, w, BH, P[color], ec=P[ec] if ec else None, lw=lw)
        d.text(x, y, label, size=10.8)

    def down(x, y1, y2, color="edge"):
        d.arrow(x, y1 - BH / 2 - 0.1, x, y2 + BH / 2 + 0.2, color=P[color])

    def side(points):
        d.path(points, color=P["accent"])

    half = BH / 2 + 0.2
    for i, title in enumerate(PANELS):
        cx = 17 + 33 * i
        l, r = cx - 7, cx + 7
        d.box(cx - 15.8, 1, 31.6, YMAX - 2, P["chip"])
        d.text(cx, YMAX - 4, title, size=12.5)
        if i == 0:      # 글 -> 암호화 -> 암호문, 암호문 -> MAC 계산
            node(l, Y[0], "글", "green")
            node(l, Y[1], "암호화", "purple")
            node(r, Y[2], "MAC 계산", "purple")
            node(l, Y[3], "암호문", "blue")
            node(r, Y[3], "MAC", "blue", ec="accent", lw=2.4)
            down(l, Y[0], Y[1])
            down(l, Y[1], Y[3])
            side([(l, Y[2]), (r - BW / 2 - 0.2, Y[2])])
            d.ax.plot([l], [Y[2]], "o", color=P["accent"], ms=7, zorder=5)
            down(r, Y[2], Y[3])
        elif i == 1:    # 글 -> MAC 계산, 글과 MAC -> 암호화
            node(l, Y[0], "글", "green")
            node(r, Y[1], "MAC 계산", "purple")
            node(cx, Y[2], "암호화", "purple", w=25.5)
            node(cx, Y[3], "암호문 (글과 MAC)", "blue", w=25.5, ec="accent", lw=2.4)
            down(l, Y[0], Y[2])
            side([(l + BW / 2 + 0.2, Y[0]), (r, Y[0]), (r, Y[1] + half)])
            down(r, Y[1], Y[2])
            down(cx, Y[2], Y[3])
        else:           # 글 -> 암호화, 글 -> MAC 계산
            node(cx, Y[0], "글", "green")
            node(l, Y[2], "암호화", "purple")
            node(r, Y[2], "MAC 계산", "purple")
            node(l, Y[3], "암호문", "blue")
            node(r, Y[3], "MAC", "blue", ec="accent", lw=2.4)
            d.path([(cx - 2.5, Y[0] - half), (cx - 2.5, Y[1]), (l, Y[1]), (l, Y[2] + half)], color=P["edge"])
            side([(cx + 2.5, Y[0] - half), (cx + 2.5, Y[1]), (r, Y[1]), (r, Y[2] + half)])
            down(l, Y[2], Y[3])
            down(r, Y[2], Y[3])


diagram("11-mac-order", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
