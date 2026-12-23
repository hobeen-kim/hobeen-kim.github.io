"""CH46 4절 혼잡 윈도의 변화(교재의 방식). 중복 ACK 3개면 절반, 시간 초과면 1 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 50


def run(first_threshold, events, rounds):
    """왕복마다의 혼잡 윈도와 문턱을 셈한다. events는 {왕복 번호: 'dup' 또는 'timeout'}."""
    cwnd, th, out = 1, first_threshold, []
    for t in range(rounds):
        out.append((t, cwnd, th))
        if t in events:
            th = max(cwnd // 2, 2)
            cwnd = th if events[t] == "dup" else 1
        else:
            cwnd = min(cwnd * 2, th) if cwnd < th else cwnd + 1
    return out


EVENTS = {7: "dup", 12: "timeout"}
DATA = run(8, EVENTS, 19)
assert [c for _, c, _ in DATA] == [1, 2, 4, 8, 9, 10, 11, 12, 6, 7, 8, 9, 10, 1, 2, 4, 5, 6, 7]
X0, Y0, DX, DY = 9.0, 6.5, 4.75, 2.85


def at(t, v):
    return X0 + t * DX, Y0 + v * DY


def draw(d):
    P, ax = d.P, d.ax
    ax.plot([X0, X0], [Y0, at(0, 14)[1]], color=P["edge"], lw=1.2)
    ax.plot([X0, at(18.6, 0)[0]], [Y0, Y0], color=P["edge"], lw=1.2)
    for v in (2, 4, 6, 8, 10, 12):
        ax.plot([X0, at(18.4, 0)[0]], [at(0, v)[1]] * 2, color=P["edge"], lw=0.5, alpha=0.45, zorder=1)
        d.text(X0 - 1.0, at(0, v)[1], str(v), size=SIZE - 1, color=P["dim"], ha="right")
    for t in range(0, 19, 2):
        d.text(at(t, 0)[0], Y0 - 1.9, str(t), size=SIZE - 1, color=P["dim"])
    d.text(at(9, 0)[0], 1.6, "왕복 횟수", size=SIZE, color=P["dim"])
    d.text(X0 - 6.8, at(0, 14)[1] + 1.4, "혼잡 윈도(세그먼트)", size=SIZE, color=P["dim"], ha="left")

    # 문턱(ssthresh): 값이 바뀔 때까지의 점선
    for a, b, th in ((0, 7.5, 8), (7.5, 12.5, 6), (12.5, 18.4, 5)):
        ax.plot([at(a, 0)[0], at(b, 0)[0]], [at(0, th)[1]] * 2, color=P["violet"], lw=1.6, ls=(0, (5, 3)), zorder=2)
        d.text(at(b, 0)[0] - 0.4, at(0, th)[1] - 1.5, f"문턱 {th}", size=SIZE - 0.5, color=P["violet"], ha="right")

    pts = [at(t, c) for t, c, _ in DATA]
    for i in range(len(pts) - 1):
        lost = i in EVENTS
        ax.plot(*zip(pts[i], pts[i + 1]), color=P["orange" if lost else "accent"], lw=2.2,
                ls=":" if lost else "-", zorder=4)
    for i, (x, y) in enumerate(pts):
        ax.plot([x], [y], marker="o", ms=5.5, color=P["orange" if i in EVENTS else "accent"], zorder=6)

    def label(t, v, s, dx=0, dy=0, color="text", ha="center"):
        x, y = at(t, v)
        ax.text(x + dx, y + dy, s, fontsize=SIZE, color=P[color], ha=ha, va="center", zorder=7,
                bbox=dict(boxstyle="square,pad=0.12", fc=P["bg"], ec="none"))

    label(1.2, 6, "느린 시작", dx=-0.6)
    label(4.4, 11, "혼잡 회피", dx=-0.8)
    label(9.4, 9, "혼잡 회피", dx=-0.8)
    label(7, 12, "중복 ACK 3개", dx=1.2, dy=2.6, color="orange", ha="left")
    label(8, 6, "빠른 재전송\n빠른 회복", dx=1.4, dy=-5.6, ha="left")
    label(12, 10, "시간 초과", dx=1.4, dy=1.8, color="orange", ha="left")
    label(14, 2, "다시 느린 시작", dx=2.0, dy=-1.2, ha="left")


diagram("46-congestion-window", draw, w=10, h=YMAX * 0.1, ymax=YMAX)
