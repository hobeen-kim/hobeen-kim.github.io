"""CH56 2절 조각의 자리: 정상, 티어드롭(겹침), 죽음의 핑(한계를 넘침) (light/dark PNG)."""
import matplotlib.pyplot as plt

from _common import diagram

SIZE = 11
YMAX = 45
X0, X1 = 19.0, 98.0
LIMIT = 65535 - 20            # IP 패킷의 최대 길이에서 헤더 20바이트를 뺀 데이터의 한계
BIG = 44 * 1480               # 1,480바이트씩 채웠을 때 마흔다섯째 조각의 자리
assert BIG == 65120 and BIG + 1480 == 66600 and LIMIT == 65515
assert (1000 / 8).is_integer() and (BIG / 8).is_integer()   # 자리는 8의 배수여야 한다


def draw(d):
    P, ax = d.P, d.ax

    def rect(x, y, w, h, color, hot=False, alpha=1.0, z=3):
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=P[color], edgecolor=P["orange"] if hot else P["edge"],
                                   lw=2.2 if hot else 1.2, alpha=alpha, zorder=z))

    def title(y, name):
        d.text(1.0, y, name, size=SIZE + 0.5, ha="left")

    def tick(x, y, s, color="dim", ha="center"):
        ax.plot([x, x], [y + 0.2, y - 0.9], color=P[color], lw=1.2, zorder=4)
        d.text(x, y - 2.3, s, size=SIZE - 1, color=P[color], ha=ha)

    # 정상과 티어드롭은 0~4,000바이트를 같은 자로 잰다
    def at(byte):
        return X0 + (X1 - X0) * byte / 4000

    y, h = 36.0, 5.4
    title(y + h / 2, "정상")
    for n, (a, b) in enumerate([(0, 1480), (1480, 2960), (2960, 3980)], 1):
        rect(at(a), y, at(b) - at(a), h, "blue")
        d.text((at(a) + at(b)) / 2, y + h / 2, f"조각 {n}", size=SIZE)
        tick(at(a), y, f"{a:,}")

    y = 21.4
    title(y + 3.6, "티어드롭")
    rect(at(0), y + 3.0, at(1480) - at(0), h, "blue")
    d.text(at(500), y + 3.0 + h / 2, "조각 1", size=SIZE)
    rect(at(1000), y - 1.0, at(2480) - at(1000), h, "brown", z=4)
    d.text(at(1980), y - 1.0 + h / 2, "조각 2", size=SIZE)
    ax.add_patch(plt.Rectangle((at(1000), y - 1.0), at(1480) - at(1000), h + 4.0, facecolor="none",
                               edgecolor=P["orange"], lw=2.4, zorder=6))
    d.text(at(1560), y + 3.0 + h / 2, "겹친 480바이트", size=SIZE - 0.5, color=P["orange"], ha="left")
    tick(at(0), y + 3.0, "0")
    tick(at(1000), y - 1.0, "1,000")

    # 죽음의 핑은 끝부분만 크게 본다
    lo, hi = 62160, 66600

    def end(byte):
        return X0 + (X1 - X0) * (byte - lo) / (hi - lo)

    y = 5.6
    title(y + h / 2, "죽음의 핑")
    for name, a, b in [("조각 43", 62160, 63640), ("조각 44", 63640, 65120)]:
        rect(end(a), y, end(b) - end(a), h, "blue")
        d.text((end(a) + end(b)) / 2, y + h / 2, name, size=SIZE)
        tick(end(a), y, f"{a:,}")
    rect(end(BIG), y, end(BIG + 1480) - end(BIG), h, "brown", hot=True)
    d.text((end(LIMIT) + end(BIG + 1480)) / 2, y + h / 2, "조각 45", size=SIZE)
    tick(end(BIG), y, f"{BIG:,}", ha="right")
    ax.plot([end(LIMIT)] * 2, [y - 1.4, y + h + 1.6], color=P["accent"], lw=2.2, zorder=7)
    d.text(end(LIMIT), y + h + 3.0, f"담을 수 있는 끝 {LIMIT:,}", size=SIZE - 0.5, color=P["accent"])


diagram("56-fragments", draw, w=10.6, h=5.0, ymax=YMAX)
