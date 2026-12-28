"""66장 2절: 가운데의 팩트가 차원 셋을 가리키는 스타 스키마. 점선은 종류를 더 떼어 낸 눈송이 스키마."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def draw(d):
    P = d.P

    def tab(x, y, w, name, cols, fill, ec=None, ls="-", dim=False):
        h = 4.6 + 3.0 * len(cols)
        d.box(x, y, w, h, P[fill], ec=ec, lw=2.0 if ec else 1.4)
        d.text(x + w / 2, y + h - 2.2, name, size=11, weight="bold", color=P["dim"] if dim else None)
        d.ax.plot([x + 0.6, x + w - 0.6], [y + h - 4.0] * 2, color=P["edge"], lw=0.9)
        for k, c in enumerate(cols):
            d.text(x + w / 2, y + h - 5.6 - 3.0 * k, c, size=9.5, color=P["dim"] if dim else None)
        return h

    tab(39, 7, 20, "sales_fact", ["order_id", "product_id", "date_id", "member_id", "qty", "amount"], "blue", ec=P["accent"])
    tab(4, 24.4, 18, "date_dim", ["date_id", "day", "year", "quarter", "month"], "blue")
    tab(4, 1.6, 18, "member_dim", ["member_id", "name", "region"], "blue")
    tab(72, 12, 18, "product_dim", ["product_id", "name", "kind"], "blue")
    d.arrow(38.6, 21.0, 22.6, 33.4, color=P["edge"])
    d.arrow(38.6, 14.4, 22.6, 8.4, color=P["edge"])
    d.arrow(59.4, 19.4, 71.6, 19.4, color=P["edge"])
    d.text(33.4, 28.8, "언제", size=10, color=P["dim"])
    d.text(31.2, 8.8, "누가", size=10, color=P["dim"])
    d.text(65.5, 21.2, "무엇을", size=10, color=P["dim"])
    d.ax.add_patch(FancyBboxPatch(
        (72, 34), 18, 8.2, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.4, edgecolor=P["dim"],
        facecolor=P["bg"], linestyle="--"))
    d.text(81, 39.8, "kind_dim", size=10.5, color=P["dim"])
    d.text(81, 36.4, "눈송이로 만들면", size=9.5, color=P["dim"])
    d.arrow(81, 26.4, 81, 33.6, color=P["dim"], ls="--")


diagram("66-star", draw, w=10, h=4.5, xmax=94, ymax=45)
