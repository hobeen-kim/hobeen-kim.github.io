"""18장: 계좌 이체 중간에 서버가 꺼질 때. 트랜잭션이 없을 때와 있을 때를 나란히 비교한다."""
from _common import diagram


def crash(d, x0, x1, y):
    """가로 지그재그 선(가운데를 비움)과 '서버 꺼짐' 라벨."""
    P = d.P
    mid = (x0 + x1) / 2
    for a, b in ((x0, mid - 8.0), (mid + 8.0, x1)):
        xs, ys = [], []
        n = 6
        for i in range(n + 1):
            xs.append(a + (b - a) * i / n)
            ys.append(y + (0.9 if i % 2 else -0.9))
        d.ax.plot(xs, ys, color=P["orange"], lw=2.2, zorder=4)
    d.text(mid, y, "서버 꺼짐", size=11.5, color=P["orange"], weight="bold")


def panel(d, x, title, steps, result, good):
    P = d.P
    w = 44.0
    d.text(x + w / 2, 53.0, title, size=12.5, weight="bold")
    y = 48.5
    for text, kind in steps:
        if kind == "crash":
            crash(d, x + 2, x + w - 2, y - 2.6)
            y -= 7.0
            continue
        fill = {"do": P["blue"], "skip": P["gray"], "fix": P["green"]}[kind]
        d.box(x + 4, y - 6.0, w - 8, 6.0, fill, lw=1.3)
        d.text(x + w / 2, y - 3.0, text, size=10.5,
               color=P["dim"] if kind == "skip" else P["text"])
        y -= 8.6
    ec = P["accent"] if good else P["orange"]
    d.box(x + 2, 2.0, w - 4, 11.0, P["chip"], ec=ec, lw=2.4)
    d.text(x + w / 2, 7.5, result, size=11, weight="bold")


def draw(d):
    P = d.P
    panel(d, 3.0, "트랜잭션 없이 (자동 커밋)", [
        ("UPDATE: A 잔액 - 10만\n(문장이 끝나자마자 확정)", "do"),
        ("", "crash"),
        ("UPDATE: B 잔액 + 10만\n(실행되지 못함)", "skip"),
        ("재시작: 되돌릴 것이 없다", "skip"),
    ], "A 900,000 · B 500,000 · C 300,000\n합계 1,700,000 (10만 원 사라짐)", good=False)
    panel(d, 53.0, "한 트랜잭션으로 묶으면", [
        ("START TRANSACTION\nUPDATE: A 잔액 - 10만 (커밋 전)", "do"),
        ("", "crash"),
        ("UPDATE: B 잔액 + 10만\n(실행되지 못함)", "skip"),
        ("재시작: 커밋 안 된 출금을\n되돌린다 (UNDO)", "fix"),
    ], "A 1,000,000 · B 500,000 · C 300,000\n합계 1,800,000 (이체 전 그대로)", good=True)
    d.ax.plot([50, 50], [2, 55], color=P["edge"], lw=1.0, ls=(0, (2, 3)))


diagram("18-transfer-crash", draw, w=12, h=6.0, xmax=100, ymax=56)
