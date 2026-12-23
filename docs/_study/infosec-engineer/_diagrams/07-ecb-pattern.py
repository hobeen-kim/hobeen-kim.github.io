"""CH7 2절 ECB가 남기는 무늬: 새싹 그림을 AES-128로 실제로 암호화한다 (light/dark PNG).

그림의 칸 하나가 16바이트 블록 하나다. 암호화는 openssl이 하고, 암호문 블록의 첫 바이트를 그 칸의 밝기로 칠한다.
"""
import subprocess

import numpy as np
from matplotlib.colors import LinearSegmentedColormap, ListedColormap

from _common import diagram

KEY = "00112233445566778899aabbccddeeff"
IV = "8f3a1c5e7d20b64990e1f2a3b4c5d607"
COLS, ROWS = 40, 30
VALUES = np.array([0x50, 0xE0, 0xA0], dtype=np.uint8)  # 바탕, 새싹, 흙의 색값


def sprout():
    """칸마다 0(바탕), 1(새싹), 2(흙)를 적은 표. 왼쪽 위가 (0, 0)이다."""
    y, x = np.mgrid[0:ROWS, 0:COLS]
    img = np.zeros((ROWS, COLS), dtype=int)
    img[((x - 19.5) / 14.5) ** 2 + ((y - 30.5) / 6.0) ** 2 <= 1] = 2
    img[(abs(x - 19.5) < 1.2) & (y > 13) & (y < 25)] = 1
    for sign in (-1, 1):  # 잎: 줄기 끝에서 바깥 위로 뻗고, 가운데가 가장 넓다
        dx, dy = sign * (x - 19.5), 15.5 - y
        length, slope = 18.5, np.radians(33)
        s = (dx * np.cos(slope) + dy * np.sin(slope)) / length
        off = -dx * np.sin(slope) + dy * np.cos(slope)
        img[(s >= 0) & (s <= 1) & (abs(off) <= 4.6 * np.sin(np.pi * np.clip(s, 0, 1) ** 0.85))] = 1
    return img


def encrypt(plain, mode):
    args = ["openssl", "enc", f"-aes-128-{mode}", "-K", KEY, "-nopad"]
    if mode != "ecb":
        args += ["-iv", IV]
    return subprocess.run(args, input=plain, capture_output=True, check=True).stdout


IMG = sprout()
PLAIN = np.repeat(VALUES[IMG].reshape(-1, 1), 16, axis=1).tobytes()  # 블록마다 같은 색값 16개
CIPHER = {m: np.frombuffer(encrypt(PLAIN, m), dtype=np.uint8)[::16].reshape(ROWS, COLS) for m in ("ecb", "cbc")}
assert len(np.unique(CIPHER["ecb"])) == 3


def luminance(color):
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return 0.3 * r + 0.59 * g + 0.11 * b


def draw(d):
    P, ax = d.P, d.ax
    own = ListedColormap([P["gray"], P["accent"], P["dim"]])
    tone = LinearSegmentedColormap.from_list("tone", sorted((P["bg"], P["text"]), key=luminance))
    pw, ph = 30, 22.5
    for i, (name, data, cmap, top) in enumerate((
            ("원본", IMG, own, 2), ("ECB로 암호화", CIPHER["ecb"], tone, 255), ("CBC로 암호화", CIPHER["cbc"], tone, 255))):
        x0, y0 = 1.5 + i * 33.5, 4.6
        ax.imshow(data, cmap=cmap, vmin=0, vmax=top, extent=(x0, x0 + pw, y0, y0 + ph), interpolation="nearest", zorder=2)
        ax.plot([x0, x0 + pw, x0 + pw, x0, x0], [y0, y0, y0 + ph, y0 + ph, y0], color=P["edge"], lw=1.0, zorder=3)
        d.text(x0 + pw / 2, 2.1, name, size=12)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 28)
    ax.set_aspect("auto")


diagram("07-ecb-pattern", draw, w=10.8, h=10.8 * 0.28, ymax=28)
