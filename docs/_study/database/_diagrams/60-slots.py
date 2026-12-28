"""60장 3절: SQL 한 문장에서 물음표로 비울 수 있는 값의 자리와 목록에서 골라야 하는 뼈대의 자리 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

LINES = [
    [("SELECT name, price FROM", None), ("product", "bone")],
    [("WHERE kind =", None), ("'모종'", "value"), ("AND price <=", None), ("2000", "value")],
    [("ORDER BY", None), ("price", "bone"), ("DESC", "bone"), ("LIMIT", None), ("20", "value")],
]


def draw(d):
    P, ax = d.P, d.ax
    ax.figure.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)   # 글자의 폭을 재기 전에 마지막 크기로 맞춘다

    def put(x, y, s):
        """글자를 왼쪽 끝을 맞춰 적고 글자의 폭을 돌려준다."""
        t = ax.text(x, y - 0.1, s, fontsize=12, color=P["text"], ha="left", va="center", zorder=5)
        box = t.get_window_extent(ax.figure.canvas.get_renderer()).transformed(ax.transData.inverted())
        return box.width

    y = 18.6
    for line in LINES:
        x = 3
        for s, kind in line:
            pad = 1.5 if kind else 0
            w = put(x + pad, y, s) + 2 * pad
            if kind:
                ax.add_patch(Rectangle((x, y - 2.0), w, 4.0, facecolor=P["blue" if kind == "value" else "purple"],
                                       edgecolor=P["accent"] if kind == "value" else P["edge"],
                                       lw=2.0 if kind == "value" else 1.2, zorder=2))
            x += w + 1.4
        y -= 6.4

    for y, fill, edge, lw, s1, s2 in (
            (15.6, "blue", "accent", 2.0, "값", "물음표로 비운다"),
            (7.4, "purple", "edge", 1.2, "뼈대", "적어 둔 목록에서 고른다")):
        ax.add_patch(Rectangle((60, y - 2.0), 10, 4.0, facecolor=P[fill], edgecolor=P[edge], lw=lw, zorder=2))
        d.text(65, y - 0.1, s1, size=12)
        d.text(72, y - 0.1, s2, size=12, ha="left")
    ax.plot([53, 53], [2.4, 21.4], color=P["edge"], lw=1.0, ls=":", zorder=1)


diagram("60-slots", draw, w=10, h=2.3, xmax=100, ymax=23)
