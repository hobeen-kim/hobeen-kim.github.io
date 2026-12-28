"""62장 2절: 주문 100만 건을 서버 넷에 나눴을 때 서버마다 받은 수. 구간으로 나눌 때와 나머지로 흩을 때(shop_big 실측)."""
from matplotlib.patches import Rectangle

from _common import diagram

RANGE = [("1번", 499856), ("2번", 207104), ("3번", 158769), ("4번", 134271)]
HASH = [("0번", 249289), ("1번", 251099), ("2번", 250830), ("3번", 248782)]
UNIT = 30 / 500000            # 주문 한 건의 길이. 두 그림이 같은 눈금을 쓴다


def bars(d, x, title, rows):
    P = d.P
    d.text(x, 27.4, title, size=11.5, ha="left")
    even = x + 5.2 + 250000 * UNIT
    d.ax.plot([even, even], [2.2, 23.2], color=P["dim"], lw=1.2, ls=(0, (4, 3)), zorder=4)
    d.text(even, 24.4, "고르게 나눈 몫 25만", size=9, color=P["dim"])
    for i, (name, n) in enumerate(rows):
        y = 18.4 - i * 5.2
        d.text(x + 4.2, y + 1.5, name, size=10, ha="right")
        d.ax.add_patch(Rectangle((x + 5.2, y), n * UNIT, 3.0, facecolor=P["blue"], edgecolor=P["edge"], lw=1.2, zorder=3))
        end = x + 5.2 + n * UNIT
        if n > 300000:
            d.text(end - 0.9, y + 1.45, f"{n:,}", size=10, ha="right")
        else:
            d.text(max(end, even) + 1.0, y + 1.45, f"{n:,}", size=10, ha="left")


def draw(d):
    bars(d, 3, "구간으로 나누기", RANGE)
    bars(d, 53, "나머지로 흩기", HASH)


diagram("62-range-hash", draw, w=10, h=2.95, xmax=100, ymax=29.5)
