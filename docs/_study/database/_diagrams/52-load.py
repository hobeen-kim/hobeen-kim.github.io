"""52장 5절: 재고 1,500판에 주문 2,000건이 몰렸을 때 방법마다 주문이 어떻게 끝났는지 (light/dark PNG).
MySQL 8.4, 손님 50명, 한 건에 1판. 세 번 재어 가운데 값이 나온 회의 수다. 버전과 SERIALIZABLE은 세 번까지 다시 했다."""
from matplotlib.patches import Rectangle

from _common import diagram

X0, UNIT = 25.0, 70.0 / 2000          # 주문 0건의 자리, 주문 한 건의 폭. 축 한 단위는 0.1인치다
H, STEP = 3.6, 5.2
ROWS = [
    ("읽고 셈해서 쓰기", 2000, 0, 0),
    ("조건을 붙인 UPDATE", 1500, 500, 0),
    ("FOR UPDATE", 1500, 500, 0),
    ("버전 확인", 1372, 0, 628),
    ("SERIALIZABLE", 1500, 35, 465),
]


def draw(d):
    P = d.P
    y = 25.4
    for name, sold, short, failed in ROWS:
        d.text(X0 - 1.6, y + H / 2, name, size=10.5, ha="right")
        x = X0
        for n, label, fc in ((sold, "팔림", "green"), (short, "모자람", "gray"), (failed, "오류", "brown")):
            if not n:
                continue
            w = n * UNIT
            bad = label == "오류" or n > 1500
            d.ax.add_patch(Rectangle((x, y), w, H, facecolor=P[fc], edgecolor=P["orange"] if bad else P["edge"],
                                     lw=2.2 if bad else 1.0, zorder=4 if bad else 3))
            if n > 100:
                d.text(x + w / 2, y + H / 2, f"{label} {n:,}", size=10)
            x += w
        y -= STEP
    line = X0 + 1500 * UNIT
    d.ax.plot([line, line], [3.2, 30.6], color=P["violet"], lw=1.8, ls=(0, (4, 3)), zorder=6)
    d.text(line, 32.2, "재고 1,500판", size=10.5, color=P["violet"])
    for n in (0, 500, 1000, 1500, 2000):
        d.text(X0 + n * UNIT, 1.4, f"{n:,}", size=9.5, color=P["dim"])
    d.text(X0 - 1.6, 1.4, "주문(건)", size=9.5, color=P["dim"], ha="right")


diagram("52-load", draw, w=10, h=3.4, xmax=100, ymax=34)
