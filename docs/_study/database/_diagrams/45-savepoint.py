"""45장 3절: 저장점을 찍고 들꽃마을에 보낸 것만 되돌린 뒤 커밋한다. 아래는 단계마다의 적립금 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

H = 6.0
STEPS = [  # (x, 너비, 말, 바탕, 민지네 농장, 초록영농조합)
    (17.5, 15, "초록영농조합에\n5,000원", "blue", "45,000", "25,000"),
    (36, 11.5, "SAVEPOINT", "chip", "", ""),
    (51, 15, "들꽃마을에\n5,000원", "miss", "40,000", "25,000"),
    (69.5, 14, "ROLLBACK TO\nSAVEPOINT", "chip", "45,000", "25,000"),
    (87, 10, "COMMIT", "chip", "45,000", "25,000"),
]


def draw(d):
    P = d.P
    y = 17.4
    d.ax.add_patch(Rectangle((16, y - H / 2 - 1.3), 82.4, H + 2.6, facecolor=P["purple"], edgecolor="none", zorder=1))
    d.text(14.6, y, "트랜잭션", size=10.5, ha="right")
    for i, (x, w, s, fill, a, b) in enumerate(STEPS):
        miss = fill == "miss"
        d.ax.add_patch(Rectangle((x, y - H / 2), w, H, facecolor=P["bg"] if miss else P[fill],
                                 edgecolor=P["orange"] if miss else P["edge"], lw=2.0 if miss else 1.2, zorder=3))
        d.text(x + w / 2, y, s, size=9.5)
        color = P["orange"] if miss else None
        d.text(x + w / 2, 8.2, a, size=10, color=color)
        d.text(x + w / 2, 3.4, b, size=10)
        if i:
            px, pw = STEPS[i - 1][:2]
            d.arrow(px + pw, y, x, y, color=P["edge"], lw=1.4)
    d.text(14.6, 8.2, "민지네 농장(원)", size=10, color=P["dim"], ha="right")
    d.text(14.6, 3.4, "초록영농조합(원)", size=10, color=P["dim"], ha="right")
    d.ax.plot([1, 98.4], [5.8, 5.8], color=P["edge"], lw=0.7, zorder=1)
    d.path([(76.5, y + H / 2 + 0.2), (76.5, 25.2), (41.7, 25.2), (41.7, y + H / 2 + 0.2)], color=P["orange"], lw=1.8)
    d.text(59, 27.0, "저장점 뒤에 한 일만 없던 일이 된다", size=10, color=P["orange"])


diagram("45-savepoint", draw, w=10, h=2.9, xmax=100, ymax=29)
