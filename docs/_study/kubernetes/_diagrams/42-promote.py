"""42장 2절: 승격하면 라벨이 옮겨 가고, 라벨로 고르는 서비스가 따라간다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def side(d, x0, title, roles, target, gone=None):
    P = d.P
    d.text(x0 + 23, 45, title, size=11)
    d.box(x0, 17, 14, 12, P["green"])
    d.text(x0 + 7, 23, "farm-pg-rw\nprimary를\n고른다", size=9.2)
    for i, role in enumerate(roles):
        y = 31 - i * 13.5
        cx = x0 + 36
        if gone == i:
            d.ax.add_patch(FancyBboxPatch((x0 + 26, y), 20, 10, boxstyle="round,pad=0.02,rounding_size=0.6",
                                          linewidth=1.6, edgecolor=P["orange"], facecolor=P["bg"], linestyle=(0, (4, 3))))
            d.text(cx, y + 5, f"farm-pg-{i + 1}\n{role}", size=9.6, color=P["orange"])
            continue
        main = i == target
        d.box(x0 + 26, y, 20, 10, P["blue"], ec=P["accent"] if main else None, lw=2.4 if main else 1.4)
        d.text(cx, y + 5, f"farm-pg-{i + 1}\n{role}", size=9.6, weight="bold" if main else "normal")
        if main:
            d.arrow(x0 + 14.6, 23 + (y - 17.5) * 0.25, x0 + 25.4, y + 5)


def draw(d):
    side(d, 1, "지우기 전", ("primary", "replica", "replica"), 0)
    side(d, 53, "2초 뒤", ("(다시 뜨는 중)", "primary", "replica"), 1, gone=0)


diagram("42-promote", draw, w=11, h=4.6, ymax=48)
