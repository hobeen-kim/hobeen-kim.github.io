"""28장 5절: 첸 표기로 그린 두 조각. 셋을 잇는 배정(마름모)과, 상담에 매달린 속성(타원)의 갈래 (light/dark PNG)."""
from matplotlib.patches import Ellipse, Polygon, Rectangle

from _common import diagram


def rect(d, cx, cy, s, w=12, h=5):
    d.ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=d.P["blue"], edgecolor=d.P["edge"], lw=1.3, zorder=3))
    d.text(cx, cy - 0.1, s, size=10.5)


def diamond(d, cx, cy, s, w=9, h=5):
    d.ax.add_patch(Polygon([(cx - w, cy), (cx, cy + h), (cx + w, cy), (cx, cy - h)], closed=True,
                           facecolor=d.P["chip"], edgecolor=d.P["edge"], lw=1.3, zorder=3))
    d.text(cx, cy - 0.1, s, size=10.5)


def oval(d, cx, cy, s, kind="plain", w=13, h=5):
    P, ax = d.P, d.ax
    ax.add_patch(Ellipse((cx, cy), w, h, facecolor=P["bg"], edgecolor=P["text"], lw=1.2,
                         ls=(0, (4, 3)) if kind == "derived" else "-", zorder=3))
    if kind == "multi":
        ax.add_patch(Ellipse((cx, cy), w - 1.5, h - 1.3, facecolor="none", edgecolor=P["text"], lw=1.2, zorder=3))
    d.text(cx, cy - 0.1, s, size=10)
    if kind == "key":
        half = len(s) * 0.72
        ax.plot([cx - half, cx + half], [cy - 1.25, cy - 1.25], color=P["text"], lw=1.1, zorder=5)


def line(d, a, b):
    d.ax.plot([a[0], b[0]], [a[1], b[1]], color=d.P["text"], lw=1.4, zorder=1)


def draw(d):
    P = d.P
    # 왼쪽: 마름모 하나가 셋을 잇는다
    x, y = 27, 22.5
    for (cx, cy), s, n, (nx, ny) in (((7, y), "회원", "N", (15.5, y + 1.7)), ((47, y), "작물", "M", (38.5, y + 1.7)),
                                     ((x, 6), "상담사", "1", (x + 1.7, 12.8))):
        line(d, (x, y), (cx, cy))
        rect(d, cx, cy, s)
        d.text(nx, ny, n, size=10.5, color=P["accent"])
    diamond(d, x, y, "배정")
    d.ax.plot([57, 57], [1.5, 31.5], color=P["edge"], lw=1.0, ls=":", zorder=1)

    # 오른쪽: 속성의 갈래
    cx, cy = 79, 18
    for (ax, ay), s, kind, note, up in (((67, 28.4), "번호", "key", "밑줄: 기본 키", 1), ((91, 28.4), "물은 때", "plain", "", 1),
                                        ((67, 7.2), "사진", "multi", "두 겹: 다중값 속성", -1),
                                        ((91, 7.2), "걸린 시간", "derived", "점선: 유도 속성", -1)):
        line(d, (cx, cy), (ax, ay))
        oval(d, ax, ay, s, kind)
        if note:
            d.text(ax, ay + (3.9 if up > 0 else -4.1), note, size=9, color=P["dim"])
    rect(d, cx, cy, "상담")


diagram("28-chen", draw, w=10, h=3.35, xmax=100, ymax=33.5)
