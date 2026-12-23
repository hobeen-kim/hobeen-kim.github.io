"""CH10 4절 스펀지 구조: 비율로 흡수하고 짜내며, 용량은 밖으로 나오지 않는다 (light/dark PNG)."""
from _common import diagram

W, YMAX = 13, 33.6
RATE, CAP, TOP = 15.4, 6.4, 26.2
F_X = [32, 54, 76]


def draw(d):
    P, ax = d.P, d.ax

    def node(x, y, w, h, label, color, ec=None, lw=1.4):
        d.box(x - w / 2, y - h / 2, w, h, P[color], ec=P[ec] if ec else None, lw=lw)
        d.text(x, y, label, size=11)

    node(8.5, RATE, 13, 7.4, "비율\n(1,088비트)", "gray")
    node(8.5, CAP, 13, 7.4, "용량\n(512비트)", "gray")
    for x in F_X:
        node(x, (RATE + CAP) / 2, 7.5, 18.4, "섞는\n함수", "purple")

    starts = [15.2] + [x + 3.9 for x in F_X]
    ends = [x - 4.0 for x in F_X] + [94]
    for x1, x2 in list(zip(starts, ends))[:3]:
        d.arrow(x1, CAP, x2, CAP, color=P["edge"])
    # 흡수: 블록이 비율에만 섞인다
    for x, x1, x2, label in ((22, 15.2, 28.0, "블록 1"), (43, 35.9, 50.0, "블록 2"), (65, 57.9, 72.0, "블록 3\n(끝에 패딩)")):
        node(x, TOP, 12.5, 6, label, "green")
        d.arrow(x, TOP - 3.2, x, RATE + 1.9, color=P["accent"])
        d.arrow(x1, RATE, x - 1.6, RATE, color=P["edge"])
        d.arrow(x + 1.5, RATE, x2, RATE, color=P["edge"])
        d.xor(x, RATE)
    # 짜내기: 비율에서만 꺼낸다
    node(91.5, TOP, 13, 6, "해시값", "blue", ec="accent", lw=2.6)
    d.path([(79.9, RATE), (91.5, RATE), (91.5, TOP - 3.2)], color=P["accent"])
    ax.plot([79.9, 85.2], [CAP, CAP], color=P["edge"], lw=1.8, zorder=4)
    ax.plot([85.2, 85.2], [CAP - 1.6, CAP + 1.6], color=P["edge"], lw=2.6, zorder=4)
    d.text(86.6, CAP, "꺼내지 않는다", size=10.5, color=P["dim"], ha="left")

    for x1, x2, label in ((15.5, 72, "흡수"), (80, 98, "짜내기")):
        ax.plot([x1, x2], [31.6, 31.6], color=P["edge"], lw=1.2)
        ax.text((x1 + x2) / 2, 31.6, label, fontsize=11, color=P["dim"], ha="center", va="center",
                bbox=dict(boxstyle="square,pad=0.35", fc=P["bg"], ec="none"), zorder=6)


diagram("10-sponge", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
