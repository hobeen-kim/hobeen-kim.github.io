"""17장 5절: LEFT JOIN의 벤 다이어그램과, 같은 쿼리의 결과를 회원마다 줄로 늘어놓은 모습 (light/dark PNG)."""
from matplotlib.patches import Ellipse, Rectangle

from _common import diagram

ROWS = [("언덕농원", ["20408", "20413"]),
        ("민지네 농장", ["20406", "20410", "20414", "20418"]),
        ("초록영농조합", ["20407", "20411", "20415"]),
        ("햇살농협", ["20409", "20412", "20417"]),
        ("들꽃마을", ["NULL"]),
        ("바람골농장", ["20416"])]


def draw(d):
    P, ax = d.P, d.ax
    # 왼쪽: 흔히 외우는 그림
    cy, r = 16.0, 10.2
    xa, xb = 12.5, 24.5
    ax.add_patch(Ellipse((xb, cy), 2 * r, 2 * r, facecolor=P["bg"], edgecolor="none", zorder=1))
    ax.add_patch(Ellipse((xa, cy), 2 * r, 2 * r, facecolor=P["blue"], edgecolor="none", zorder=2))
    for x in (xa, xb):
        ax.add_patch(Ellipse((x, cy), 2 * r, 2 * r, facecolor="none", edgecolor=P["edge"], lw=1.6, zorder=3))
    d.text(xa - 4.6, cy, "member\n6행", size=10.5)
    d.text(xb + 4.8, cy, "orders\n13행", size=10.5, color=P["dim"])
    d.text((xa + xb) / 2, 30.4, "어느 쪽이 남나", size=10.5)

    # 오른쪽: 결과의 행을 하나씩
    x0, w, h, step = 57, 8.6, 3.2, 3.95
    d.text(69, 30.4, "몇 행이 되나", size=10.5)
    y = 24.6
    for name, orders in ROWS:
        d.text(x0 - 1.4, y + h / 2 - 0.1, name, size=10, ha="right")
        for i, s in enumerate(orders):
            null = s == "NULL"
            ax.add_patch(Rectangle((x0 + i * (w + 0.7), y), w, h, facecolor=P["bg" if null else "blue"],
                                   edgecolor=P["edge"], lw=1.0, ls=(0, (3, 3)) if null else "-", zorder=2))
            d.text(x0 + i * (w + 0.7) + w / 2, y + h / 2 - 0.1, s, size=9.5, color=P["dim"] if null else None)
        d.text(99, y + h / 2 - 0.1, f"{len(orders)}행", size=10, color=P["accent"], ha="right")
        y -= step
    ax.plot([x0 - 13, 99], [y + step - 0.7] * 2, color=P["edge"], lw=1.0, zorder=1)
    d.text(99, y + step - 2.6, f"{sum(len(o) for _, o in ROWS)}행", size=10.5, color=P["accent"], ha="right")


diagram("17-venn-rows", draw, w=10, h=3.25, xmax=100, ymax=32.5)
