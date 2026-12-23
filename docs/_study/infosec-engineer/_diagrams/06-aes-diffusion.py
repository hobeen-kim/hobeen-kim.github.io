"""CH6 2절 AES의 확산: 바뀐 한 바이트가 두 라운드 만에 16바이트로 번진다 (light/dark PNG)."""
from _common import diagram, plt

W, YMAX = 11.6, 43
CELL = 3.7
XS = [20, 43, 66, 89]
ROWS = [(29.5, "1라운드"), (8.6, "2라운드")]


def shift(s):                            # r행을 왼쪽으로 r칸
    return {(r, (c - r) % 4) for r, c in s}


def mix(s):                              # 한 바이트라도 바뀐 열은 네 바이트가 모두 바뀐다
    return {(r, c) for _, c in s for r in range(4)}


def draw(d):
    P, ax = d.P, d.ax

    def grid(x, y, hot, title):
        d.text(x, y + 9.6, title, size=10.5)
        for r in range(4):
            for c in range(4):
                ax.add_patch(plt.Rectangle((x + CELL * (c - 2), y + CELL * (1 - r)), CELL, CELL,
                                           facecolor=P["accent"] if (r, c) in hot else P["chip"], edgecolor=P["edge"], lw=1.3, zorder=4))

    state = {(3, 3)}                     # 습도의 끝자리: 마지막 바이트
    for (y, label), first in zip(ROWS, ("들어온 값", "1라운드를 마친 값")):
        d.text(1, y, label, size=12, weight="bold", ha="left")
        steps = [(first, state), ("SubBytes", state)]
        state = shift(state)
        steps.append(("ShiftRows", state))
        state = mix(state)
        steps.append(("MixColumns", state))
        for i, (x, (title, hot)) in enumerate(zip(XS, steps)):
            grid(x, y, hot, title)
            if i:
                d.path([(XS[i - 1] + CELL * 2 + 1, y), (x - CELL * 2 - 1, y)], color=P["edge"])


diagram("06-aes-diffusion", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
