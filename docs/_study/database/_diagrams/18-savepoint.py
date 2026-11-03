"""18장: SAVEPOINT와 ROLLBACK TO SAVEPOINT. 저장점 뒤의 변경만 취소하고 트랜잭션은 이어 간다."""
from _common import diagram

STEPS = [
    ("START\nTRANSACTION", "gray", ""),
    ("UPDATE\nA - 10만", "blue", "A 900,000"),
    ("SAVEPOINT\nafter_debit", "purple", ""),
    ("UPDATE\nC + 10만\n(실수)", "cancel", "C 400,000\n→ 취소됨"),
    ("ROLLBACK TO\nSAVEPOINT\nafter_debit", "brown", ""),
    ("UPDATE\nB + 10만", "blue", "B 600,000"),
    ("COMMIT", "green", "A·B 변경만\n확정"),
]


def draw(d):
    P = d.P
    bw, gap, x0, y, bh = 12.4, 1.8, 1.5, 9.5, 12.5
    xs = [x0 + i * (bw + gap) for i in range(len(STEPS))]
    for i, (label, kind, below) in enumerate(STEPS):
        x = xs[i]
        if kind == "cancel":
            d.box(x, y, bw, bh, P["chip"], ec=P["orange"], lw=2.2)
            d.text(x + bw / 2, y + bh / 2, label, size=10, color=P["dim"])
        else:
            d.box(x, y, bw, bh, P[kind], lw=1.4)
            d.text(x + bw / 2, y + bh / 2, label, size=10)
        if below:
            color = P["orange"] if kind == "cancel" else P["accent"]
            d.text(x + bw / 2, y - 4.6, below, size=9.5, color=color, weight="bold")
        if i < len(STEPS) - 1:
            d.arrow(x + bw + 0.1, y + bh / 2, x + bw + gap - 0.1, y + bh / 2,
                    color=P["edge"], lw=1.4)
    # ROLLBACK TO에서 저장점으로 되돌아가는 곡선 화살표
    d.arrow(xs[4] + bw / 2, y + bh + 0.6, xs[2] + bw / 2, y + bh + 0.6,
            color=P["orange"], lw=2.0, rad=0.45)
    d.text((xs[2] + xs[4]) / 2 + bw / 2, y + bh + 9.6, "저장점으로 되돌아감", size=10.5,
           color=P["orange"], weight="bold")


diagram("18-savepoint", draw, w=13, h=3.8, xmax=100, ymax=35)
