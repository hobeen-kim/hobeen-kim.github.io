"""16장 4절: WHERE는 취소된 주문 하나를, HAVING은 세 건이 안 되는 회원의 묶음을 거르는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

ROWS = [("1041", ["20408", "20413"]), ("1042", ["20406", "20410", "20414", "20418"]),
        ("1043", ["20407", "20411", "20415"]), ("1044", ["20409", "20412", "20417"]), ("1046", ["20416"])]
CANCELED = "20409"


def draw(d):
    P, ax = d.P, d.ax
    x0, w, h, step = 11, 9.2, 3.2, 4.2
    d.text(x0, 26.0, "WHERE가 남긴 주문 (점선은 취소되어 빠진 것)", size=10.5, ha="left")
    d.text(60.5, 26.0, "COUNT(*)", size=10.5)
    d.text(82, 26.0, "HAVING COUNT(*) >= 3", size=10.5)
    y = 20.4
    for member, orders in ROWS:
        mid = y + h / 2 - 0.1
        d.text(1, mid, member, size=10, ha="left")
        for i, no in enumerate(orders):
            off = no == CANCELED
            ax.add_patch(Rectangle((x0 + i * (w + 0.8), y), w, h, facecolor=P["bg" if off else "blue"],
                                   edgecolor=P["edge"], lw=1.0, ls=(0, (3, 3)) if off else "-", zorder=2))
            d.text(x0 + i * (w + 0.8) + w / 2, mid, no, size=9.5, color=P["dim"] if off else None)
        n = sum(no != CANCELED for no in orders)
        keep = n >= 3
        d.text(60.5, mid, str(n), size=11, color=None if keep else P["dim"])
        if keep:
            d.arrow(64.5, mid, 74, mid, lw=1.7)
        d.text(75.6, mid, "결과에 남는다" if keep else "묶음째 빠진다", size=10, ha="left",
               color=P["accent"] if keep else P["dim"])
        y -= step


diagram("16-where-having", draw, w=10, h=2.82, xmax=100, ymax=28.2)
