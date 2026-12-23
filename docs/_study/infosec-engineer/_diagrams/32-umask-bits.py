"""CH32 2절 umask가 비트를 끄는 과정: 027과 033 (light/dark PNG)."""
from _common import diagram

PANELS = [("umask 027", 0o027), ("umask 033", 0o033)]
ASK = 0o666


def bits(mode):
    return [(mode >> (8 - i)) & 1 for i in range(9)]


def draw(d):
    P = d.P
    cell, h = 3.5, 5.4
    for n, (title, mask) in enumerate(PANELS):
        ox = 1 + n * 51
        left = ox + 13.5
        xs = [left + i * cell + (i // 3) * 0.9 for i in range(9)]
        want, off, new = bits(ASK), bits(mask), bits(ASK & ~mask)
        d.text(left + 16.6, 37.2, title, size=13)
        for i, ch in enumerate("rwxrwxrwx"):
            d.text(xs[i] + cell / 2, 32.4, ch, size=11, color=P["dim"])
        for y, label, row in ((23.6, f"요청한 권한\n{ASK:03o}", want),
                              (14.4, f"umask\n{mask:03o}", off),
                              (3.0, f"새 파일\n{ASK & ~mask:03o}", new)):
            d.text(ox + 6, y + h / 2, label, size=11)
            for i, b in enumerate(row):
                d.box(xs[i], y, cell, h, P["blue"] if b else P["chip"], lw=1.2, r=0.02)
                d.text(xs[i] + cell / 2, y + h / 2, str(b), size=13)
        # 1이던 것이 0으로 꺼진 칸만 강조한다
        for i in range(9):
            if want[i] and off[i]:
                d.box(xs[i], 3.0, cell, h, P["chip"], ec=P["accent"], lw=2.4, r=0.02)
        d.arrow(left + 16.6, 13.6, left + 16.6, 9.2, lw=1.6)
    d.ax.plot([50.2, 50.2], [2, 39], color=P["edge"], lw=1, ls=":", zorder=1)


diagram("32-umask-bits", draw, w=12, h=4.4, ymax=40)
