"""21장 그림: FOR UPDATE SKIP LOCKED로 여러 워커가 작업 큐 테이블에서 서로 다른 행을 가져간다.
워커 1, 2, 3이 이 순서로 같은 쿼리(ORDER BY id LIMIT 2 FOR UPDATE SKIP LOCKED)를 실행한 상태."""
from _common import diagram


def label(d, x, y, s, color, size=10, ha="center"):
    d.ax.text(x, y, s, fontsize=size, color=color, ha=ha, va="center", zorder=7,
              bbox=dict(facecolor=d.P["bg"], edgecolor="none", pad=1.0))


def draw(d):
    P = d.P
    workers = [
        ("워커 1", P["blue"], (1, 2), "1, 2를 잠금", "워커 1이 잠금"),
        ("워커 2", P["green"], (3, 4), "1, 2는 건너뛰고 3, 4를 잠금", "워커 2가 잠금"),
        ("워커 3", P["purple"], (5, 6), "1~4는 건너뛰고 5, 6을 잠금", "워커 3이 잠금"),
    ]
    top, rh, gap = 38.5, 5.4, 1.0
    row_y = {i: top - (i - 1) * (rh + gap) for i in range(1, 7)}
    d.text(72, 44.5, "jobs 테이블 (status = 'READY')", size=10.5, color=P["dim"])
    for name, fc, (a, b), text, owner in workers:
        for i in (a, b):
            y = row_y[i]
            d.box(60, y - rh / 2, 24, rh, fc, lw=1.6)
            d.text(64, y, f"id {i}", size=10.5, ha="left")
            d.text(80.5, y, owner, size=9.5, color=P["dim"], ha="right")
    for (name, fc, (a, b), text, owner), wy in zip(workers, (35.25, 22.45, 9.65)):
        d.box(3, wy - 3.2, 14, 6.4, fc, lw=1.6)
        d.text(10, wy, name, size=11.5)
        ty = (row_y[a] + row_y[b]) / 2
        d.arrow(17.3, wy, 59.6, ty, color=P["accent"])
        label(d, 38.5, (wy + ty) / 2 + 2.1, text, P["accent"], size=10)


diagram("21-skip-locked", draw, w=12, h=5.0, xmax=100, ymax=47)
