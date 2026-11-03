"""10장: 알림 규칙의 for: 2m. 계속되는 지연만 발화하고 한 번 튄 값은 거른다.

데이터는 promtool test rules로 확인한 예와 같다(30초마다 평가, expr: 지연 > 10초).
replica-1: 0 0 15 15 15 15 15 15 15  → 1분부터 pending, 3분에 firing
replica-2: 0 0 30 0 0 0 0 0 0        → 1분에 pending, 1분 30초에 해제, 발화 없음
"""
from _common import diagram

TS = [i * 0.5 for i in range(9)]          # 0, 0.5, ..., 4분
R1 = [0, 0, 15, 15, 15, 15, 15, 15, 15]
R2 = [0, 0, 30, 0, 0, 0, 0, 0, 0]
K = 0.42                                    # 1초당 높이


def xp(t):
    return 16 + t * 19


def draw(d):
    P = d.P
    ax = d.ax

    def panel(base, values, name):
        d.text(7.5, base + 5, name, size=10, weight="bold")
        ax.plot([xp(0), xp(4)], [base, base], color=P["edge"], lw=0.8)
        yth = base + 10 * K
        ax.plot([xp(0), xp(4)], [yth, yth], color=P["orange"], lw=1.0, ls="--")
        d.text(xp(4) + 1.0, yth, "> 10초", size=8.8, color=P["orange"], ha="left")
        xs = [xp(t) for t in TS]
        ys = [base + v * K for v in values]
        ax.step(xs, ys, where="post", color=P["accent"], lw=2.0, zorder=4)
        ax.scatter(xs, ys, s=14, color=P["accent"], zorder=5)

    def band(y, segs):
        for t1, t2, label, solid in segs:
            fc = P["orange"] if solid else P["bg"]
            d.box(xp(t1), y, xp(t2) - xp(t1), 2.6, fc, ec=P["orange"], lw=1.2)
            d.text((xp(t1) + xp(t2)) / 2, y + 1.3, label, size=8.6,
                   color=P["bg"] if solid else P["orange"], weight="bold" if solid else "normal")

    # replica-1
    panel(28, R1, "replica-1\n15초 지연이 계속")
    band(23.6, [(1, 3, "pending (2분 기다림)", False), (3, 4, "firing", True)])
    # replica-2
    panel(7, R2, "replica-2\n30초 한 번 튐")
    band(2.6, [(1, 1.5, "pending", False)])
    d.text(xp(1.5) + 1.2, 3.9, "다음 평가에서 조건이 풀려 발화하지 않는다", size=8.8, color=P["dim"], ha="left")

    for t in (0, 1, 2, 3, 4):
        d.text(xp(t), 43.5, f"{t}분", size=9, color=P["dim"])
        ax.plot([xp(t), xp(t)], [2.0, 42.2], color=P["edge"], lw=0.5, alpha=0.4, zorder=1)


diagram("10-alert-for", draw, w=12, h=5.4, xmax=100, ymax=45)
