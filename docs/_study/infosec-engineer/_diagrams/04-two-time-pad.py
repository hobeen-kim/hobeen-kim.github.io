"""CH4 3절 같은 패드를 두 번 쓰면: 두 그림을 같은 난수로 XOR하고, 두 암호문을 XOR한다 (light/dark PNG).

그림의 칸 하나가 한 비트다. 패드는 칸마다 하나씩 뽑은 난수이고, 라이트와 다크가 같은 그림이 되게 씨앗을 고정했다.
"""
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.path import Path
from matplotlib.textpath import TextPath

from _common import diagram, set_korean_font

COLS, ROWS = 78, 52
y, x = np.mgrid[0:ROWS, 0:COLS]


def sprout():
    img = np.zeros((ROWS, COLS), dtype=int)
    img[((x - 38.5) / 29) ** 2 + ((y - 53) / 11.0) ** 2 <= 1] = 1
    img[(abs(x - 38.5) < 1.8) & (y > 22) & (y < 45)] = 1
    for sign in (-1, 1):
        dx, dy = sign * (x - 38.5), 26.0 - y
        length, slope = 35.0, np.radians(33)
        s = (dx * np.cos(slope) + dy * np.sin(slope)) / length
        off = -dx * np.sin(slope) + dy * np.cos(slope)
        img[(s >= 0) & (s <= 1) & (abs(off) <= 8.4 * np.sin(np.pi * np.clip(s, 0, 1) ** 0.85))] = 1
    return img


def words(text, size, middle):
    """글자를 칸으로 옮긴다. middle은 글자의 가운데가 놓일 줄이다."""
    set_korean_font()
    path = TextPath((0, 0), text, size=size)
    box = path.get_extents()
    points = np.column_stack([(x.ravel() + 0.5) - COLS / 2 + (box.x0 + box.x1) / 2,
                              middle - (y.ravel() + 0.5) + (box.y0 + box.y1) / 2])
    img = np.zeros(ROWS * COLS, dtype=int)
    for polygon in path.to_polygons():      # 구멍은 겹치는 횟수가 짝수라 다시 0이 된다
        img ^= Path(polygon).contains_points(points).astype(int)
    img = img.reshape(ROWS, COLS)
    return img | np.roll(img, 1, axis=1) | np.roll(img, 1, axis=0)      # 획을 한 칸 굵게 한다


PLAIN = [sprout(), words("SHIP 500", 17.5, 27)]
PAD = np.random.default_rng(20261222).integers(0, 2, size=(ROWS, COLS))
CIPHER = [p ^ PAD for p in PLAIN]
MIXED = CIPHER[0] ^ CIPHER[1]
assert (MIXED == PLAIN[0] ^ PLAIN[1]).all()

W, YMAX = 10, 46
PW = 24.5
PH = PW * ROWS / COLS                       # 가로와 세로의 한 단위가 같은 길이다


def draw(d):
    P, ax = d.P, d.ax

    def panel(x0, y0, img, label, ink):
        ax.imshow(img, cmap=ListedColormap([P["chip"], P[ink]]), vmin=0, vmax=1, interpolation="nearest",
                  extent=(x0, x0 + PW, y0, y0 + PH), zorder=2)
        ax.plot([x0, x0 + PW, x0 + PW, x0, x0], [y0, y0, y0 + PH, y0 + PH, y0], color=P["edge"], lw=1.0, zorder=3)
        d.text(x0 + PW / 2, y0 + PH + 1.9, label, size=11)

    rows = (26.0, 2.2)
    for i, y0 in enumerate(rows):
        panel(1, y0, PLAIN[i], f"평문 {i + 1}", "accent")
        panel(38.5, y0, CIPHER[i], f"암호문 {i + 1}", "dim")
        d.arrow(26.4, y0 + PH / 2, 37.6, y0 + PH / 2)
        d.text(32, y0 + PH / 2 + 3.6, "같은 패드와\nXOR", size=9.5)
    mid = (rows[0] + rows[1]) / 2
    panel(74.5, mid, MIXED, "암호문 1과 2를 XOR", "orange")
    for y0, side in ((rows[0], 3.6), (rows[1], -3.6)):
        d.arrow(63.9, y0 + PH / 2, 73.6, mid + PH / 2 + side, color=P["orange"])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, YMAX)
    ax.set_aspect("auto")


diagram("04-two-time-pad", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
