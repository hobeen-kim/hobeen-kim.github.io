"""고른 것 다섯, 깔린 것 98, 새 판을 올릴 수 있는 계정 119 (light/dark PNG).

2026-12-22에 npm 11.20.0(macOS, arm64)으로 react, react-dom, vite, typescript, eslint를 골라 세어 본 값이다.
"""
from matplotlib.patches import Circle, Rectangle

from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    top, pitch, size = 17.0, 2.32, 1.76
    picked = ("react", "react-dom", "vite", "typescript", "eslint")
    d.text(9.5, 21.6, "고른 것 5개", size=11.5, weight="bold")
    for i, name in enumerate(picked):
        y = top - i * 3.36 - 0.9
        d.box(1.5, y, 16, 2.7, P["blue"], r=0.02)
        d.text(9.5, y + 1.35, name, size=10)
    d.arrow(18.6, 10.4, 22.6, 10.4, color=P["dim"])

    x0 = 24
    d.text(x0 + 14 * pitch / 2, 21.6, "깔린 것 98개", size=11.5, weight="bold")
    for i in range(98):
        row, col = i % 7, i // 7
        mine = i < 5
        ax.add_patch(Rectangle((x0 + col * pitch, top - row * pitch), size, size, lw=0.8,
                               fc=P["blue"] if mine else P["brown"], ec=P["accent"] if mine else P["edge"]))
    d.arrow(57.4, 10.4, 61.4, 10.4, color=P["dim"])

    x1, pc = 63, 2.16
    d.text(x1 + 17 * pc / 2, 21.6, "새 판을 올릴 수 있는 계정 119개", size=11.5, weight="bold")
    for i in range(119):
        row, col = i % 7, i // 7
        ax.add_patch(Circle((x1 + col * pc + 0.85, top - row * pitch + 0.88), 0.82, lw=0.8, fc=P["purple"], ec=P["edge"]))


diagram("12-chosen-and-followed", draw, w=10.6, h=2.52, ymax=23.8)
