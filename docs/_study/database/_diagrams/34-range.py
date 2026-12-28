"""34장 3절: LIKE 'user123%'를 한 번 내려간 뒤 리프를 옆으로 따라 읽는다. 항목 수는 실제 인덱스에서 센 것이다."""
from _common import diagram, plt

LEAVES = [                       # 첫 항목, 끝 항목, 이 리프에서 읽은 수, 읽기 시작한 자리(전체 392개)
    ("user12293", "user123281", 315, 77),
    ("user123282", "user123634", 392, 0),
    ("user123635", "user123988", 392, 0),
    ("user123989", "user12434", 12, 0),
]
W, H, GAP, X0, Y = 21.5, 8.0, 5.0, 2.5, 5.0


def draw(d):
    P = d.P
    # 위쪽: 루트와 브랜치는 한 번만 거친다
    d.box(39, 31.6, 22, 5.4, P["green"], ec=P["accent"], lw=2.2)
    d.text(50, 34.3, "루트", size=11)
    d.box(39, 21.8, 22, 5.4, P["green"], ec=P["accent"], lw=2.2)
    d.text(50, 24.5, "브랜치", size=11)
    d.arrow(50, 31.2, 50, 27.7, lw=2.4)

    for i, (first, last, n, start) in enumerate(LEAVES):
        x = X0 + i * (W + GAP)
        d.ax.add_patch(plt.Rectangle((x, Y), W, H, facecolor=P["green"], edgecolor="none", zorder=2))
        d.ax.add_patch(plt.Rectangle((x + W * start / 392, Y), W * n / 392, H, facecolor=P["accent"],
                                     alpha=0.42, edgecolor="none", zorder=3))
        d.ax.add_patch(plt.Rectangle((x, Y), W, H, facecolor="none", edgecolor=P["edge"], lw=1.4, zorder=4))
        d.text(x + W * (0.12 if n < 100 else (start + n / 2) / 392), Y + H / 2, f"{n}개", size=12)
        d.text(x, Y - 2.0, first, size=9.5, ha="left", color=P["dim"])
        d.text(x + W, Y - 2.0, last, size=9.5, ha="right", color=P["dim"])
        if i < 3:
            d.arrow(x + W + 0.5, Y + H / 2, x + W + GAP - 0.5, Y + H / 2, lw=2.4)

    # 시작하는 자리와 멈추는 자리
    sx = X0 + W * 77 / 392
    d.arrow(42, 21.4, sx + 0.3, Y + H + 0.7, lw=2.4)
    d.text(sx - 4.0, Y + H + 7.4, "user123부터 읽는다", size=10, ha="left")
    ex = X0 + 3 * (W + GAP) + W * 12 / 392
    d.arrow(ex + 0.4, Y + H + 5.6, ex + 0.4, Y + H + 0.7, color=P["edge"], lw=1.6)
    d.text(ex + 0.4, Y + H + 7.4, "user124에서 멈춘다", size=10)


diagram("34-range", draw, w=11.5, h=4.2, xmax=107, ymax=38.5)
