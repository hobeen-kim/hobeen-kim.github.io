"""5장 3절 벤 다이어그램: INNER, LEFT, RIGHT, FULL OUTER JOIN이 남기는 영역 (light/dark PNG).

원 A는 직원 테이블의 행, 원 B는 부서 테이블의 행, 겹친 부분은 서로 짝이 있는 행이다.
"""
from matplotlib.colors import to_rgb
from matplotlib.patches import Circle

from _common import diagram

R = 6.4
PANELS = [
    ("INNER JOIN", "both"),
    ("LEFT JOIN", "a"),
    ("RIGHT JOIN", "b"),
    ("FULL OUTER JOIN", "all"),
]


def mix(c1, c2, t):
    """c1을 t만큼, c2를 1-t만큼 섞은 불투명 색."""
    a, b = to_rgb(c1), to_rgb(c2)
    return tuple(t * x + (1 - t) * y for x, y in zip(a, b))


def venn(d, cx, cy, mode):
    P = d.P
    ax = d.ax
    xa, xb = cx - 3.4, cx + 3.4
    fill = mix(P["accent"], P["bg"], 0.32)
    if mode in ("a", "all"):
        ax.add_patch(Circle((xa, cy), R, facecolor=fill, edgecolor="none", zorder=1))
    if mode in ("b", "all"):
        ax.add_patch(Circle((xb, cy), R, facecolor=fill, edgecolor="none", zorder=1))
    if mode == "both":
        inter = Circle((xa, cy), R, facecolor=fill, edgecolor="none", zorder=1)
        clip = Circle((xb, cy), R, transform=ax.transData)
        ax.add_patch(inter)
        inter.set_clip_path(clip)
    for x in (xa, xb):
        ax.add_patch(Circle((x, cy), R, facecolor="none", edgecolor=P["edge"],
                            linewidth=1.6, zorder=3))
    d.text(xa - 3.0, cy, "A\n직원", size=9.5, color=P["text"])
    d.text(xb + 3.0, cy, "B\n부서", size=9.5, color=P["text"])
    d.text(cx, cy, "짝", size=9, color=P["text"])


def draw(d):
    P = d.P
    for k, (label, mode) in enumerate(PANELS):
        cx = 12.5 + k * 25
        venn(d, cx, 15.5, mode)
        d.text(cx, 4.2, label, size=11, weight="bold", color=P["accent"])


diagram("05-venn", draw, w=12.5, h=3.25, xmax=100, ymax=26)
