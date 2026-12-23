"""CH5 2절 파이스텔 구조: 두 라운드 암호화와 복호화. 키의 순서만 다르다 (light/dark PNG)."""
from _common import diagram

W, YMAX = 12.4, 62
BW, BH = 14.5, 6
TOP, F1, MID, F2, END = 52, 42, 27.5, 17.5, 5
K1, K2 = "1010", "0101"
# 본문의 계산과 같은 값: 왼쪽, 오른쪽을 위에서 아래로
PANELS = [
    ("암호화", 1, "green", "blue", [("0110", "1101"), ("1101", "1110"), ("1001", "1110")], [("키 1", K1, "1000"), ("키 2", K2, "0100")]),
    ("복호화", 51, "blue", "green", [("1001", "1110"), ("1110", "1101"), ("0110", "1101")], [("키 2", K2, "0100"), ("키 1", K1, "1000")]),
]


def draw(d):
    P, ax = d.P, d.ax

    def half(x, y, name, bits, color):
        d.box(x - BW / 2, y - BH / 2, BW, BH, P[color])
        d.text(x, y, f"{name}  {bits}", size=11)

    for title, left, first, last, states, keys in PANELS:
        xl, xr, xf = left + 9.5, left + 38.5, left + 24
        d.box(left, 0.8, 48, YMAX - 1.6, P["chip"])
        d.text(left + 24, YMAX - 3.4, title, size=13, weight="bold")
        half(xl, TOP, "왼쪽", states[0][0], first)
        half(xr, TOP, "오른쪽", states[0][1], first)
        half(xl, MID, "왼쪽", states[1][0], "gray")
        half(xr, MID, "오른쪽", states[1][1], "gray")
        half(xl, END, "왼쪽", states[2][0], last)
        half(xr, END, "오른쪽", states[2][1], last)
        for y, above, below, (key, bits, out) in ((F1, TOP, MID, keys[0]), (F2, MID, END, keys[1])):
            d.box(xf - 5, y - 3, 10, 6, P["purple"])
            d.text(xf, y, "F", size=13)
            d.box(xf - 5.6, y + 5.8, 11.2, 4.4, P["gray"])
            d.text(xf, y + 8, f"{key}  {bits}", size=10)
            d.arrow(xf, y + 5.7, xf, y + 3, color=P["edge"], lw=1.6)
            d.xor(xl, y)
            d.path([(xf - 5.1, y), (xl + 1.5, y)], color=P["edge"])
            d.text((xf - 5 + xl + 1.4) / 2, y + 1.9, out, size=9.5, color=P["dim"])
            d.path([(xl, above - BH / 2), (xl, y + 1.7)], color=P["edge"])
            ax.plot([xr], [y], "o", color=P["accent"], ms=6, zorder=6)
            d.path([(xr, y), (xf + 5.1, y)])
            if below == MID:  # 두 절반이 자리를 맞바꾼다
                d.path([(xr, above - BH / 2), (xr, y - 4.2), (xl, below + 5.2), (xl, below + BH / 2)])
                d.path([(xl, y - 1.7), (xl, y - 4.2), (xr, below + 5.2), (xr, below + BH / 2)], color=P["edge"])
            else:             # 마지막 라운드에서는 바꾸지 않는다
                d.path([(xr, above - BH / 2), (xr, below + BH / 2)])
                d.path([(xl, y - 1.7), (xl, below + BH / 2)], color=P["edge"])


diagram("05-feistel", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
