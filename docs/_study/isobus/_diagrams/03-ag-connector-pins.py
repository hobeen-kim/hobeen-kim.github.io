"""CH3 7절 진단 커넥터의 아홉 핀이 어느 버스에 이어지는지 (light/dark PNG)."""
from matplotlib.patches import Circle

from _common import diagram

# (핀, 신호, 색 키)
PINS = [
    ("A", "접지", "gray"), ("B", "전원", "gray"),
    ("C", "CAN_H", "blue"), ("D", "CAN_L", "blue"),
    ("E", "정하지 않음", None), ("F", "정하지 않음", None), ("G", "정하지 않음", None),
    ("H", "CAN_H", "green"), ("J", "CAN_L", "green"),
]
TOP, STEP = 45.5, 4.9


def draw(d):
    P = d.P
    y = {p: TOP - i * STEP for i, (p, _, _) in enumerate(PINS)}

    d.box(36, 3, 28, 46, P["chip"], ec=P["accent"], lw=1.8)
    for pin, signal, key in PINS:
        d.ax.add_patch(Circle((41, y[pin]), 1.75, facecolor=P[key] if key else P["bg"],
                              edgecolor=P["edge"], linewidth=1.3, zorder=3))
        d.text(41, y[pin], pin, size=11, weight="bold")
        d.text(45, y[pin], signal, size=11, ha="left", color=P["text"] if key else P["dim"])

    def side(x, pins, title, sub, key, left):
        mid = sum(y[p] for p in pins) / len(pins)
        d.box(x, mid - 6, 27, 12, P[key])
        d.text(x + 13.5, mid + 1.9, title, size=12, weight="bold")
        d.text(x + 13.5, mid - 2.4, sub, size=10, color=P["dim"])
        edge = x + 27 if left else x
        pin_edge = 36 if left else 64
        for p in pins:
            d.arrow(pin_edge, y[p], edge, mid + (y[p] - mid) * 0.5, lw=1.7, style="-")

    side(2, ["C", "D"], "트랙터 버스", "엔진, 변속기", "blue", True)
    side(71, ["H", "J"], "작업기 버스", "화면(VT), 작업기", "green", False)
    side(71, ["A", "B"], "배터리", "음극, 양극", "gray", False)


diagram("03-ag-connector-pins", draw, w=11, h=5.8, xmax=100, ymax=52)
