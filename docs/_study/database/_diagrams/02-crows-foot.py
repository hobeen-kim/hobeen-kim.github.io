"""2장 7절: Crow's Foot 끝 기호 네 가지. 엔터티 B 쪽 끝에 그린 모양과 Mermaid 오른쪽 표기."""
from matplotlib.patches import Circle

from _common import diagram


def mark(d, x, y, ux, uy, kind):
    P, ax = d.P, d.ax
    color = P["text"]
    px, py = -uy, ux
    s = 1.5

    def bar(t):
        cx, cy = x + ux * t, y + uy * t
        ax.plot([cx - px * s, cx + px * s], [cy - py * s, cy + py * s], color=color, lw=1.8, zorder=4)

    def circ(t):
        ax.add_patch(Circle((x + ux * t, y + uy * t), 0.95, facecolor=P["bg"], edgecolor=color,
                            lw=1.5, zorder=5))

    def crow(t):
        apex = (x + ux * t, y + uy * t)
        for k in (-1, 0, 1):
            ax.plot([apex[0], x + px * s * k * 1.1], [apex[1], y + py * s * k * 1.1], color=color,
                    lw=1.8, zorder=4)

    if kind == "||":
        bar(1.2)
        bar(2.4)
    elif kind == "o|":
        bar(1.2)
        circ(3.2)
    elif kind == "|{":
        crow(2.6)
        bar(3.5)
    elif kind == "o{":
        crow(2.6)
        circ(4.2)


def draw(d):
    P = d.P
    rows = [("||", "정확히 하나 (필수)"), ("o|", "0 또는 하나 (선택)"),
            ("|{", "하나 이상 (필수, 다수)"), ("o{", "0 또는 다수 (선택, 다수)")]
    for i, (code, meaning) in enumerate(rows):
        y = 33 - i * 9
        d.box(1, y - 3, 7, 6, P["blue"], lw=1.1)
        d.text(4.5, y, "A", size=10, weight="bold")
        d.ax.plot([8, 32], [y, y], color=P["text"], lw=1.5, zorder=3)
        d.box(32, y - 3, 7, 6, P["green"], lw=1.1)
        d.text(35.5, y, "B", size=10, weight="bold")
        mark(d, 32, y, -1, 0, code)
        d.text(47, y, code, size=12, weight="bold", color=P["accent"])
        d.text(55, y, meaning, size=11, ha="left")


diagram("02-crows-foot", draw, w=10, h=4, xmax=100, ymax=40)
