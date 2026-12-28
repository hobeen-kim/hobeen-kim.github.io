"""49장 2절: 적립금을 옮기는 트랜잭션이 쥔 락의 수. 2단계 로킹과 엄격한 2단계 로킹 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

Y0, STEP = 4.6, 5.4   # 락 0개의 높이, 락 하나의 높이. 축 한 단위는 0.1인치다
W = 45


def panel(d, x0, title, bands, events, commit):
    """bands: (시작, 끝, 이름, 색), events: (시각, 그 뒤에 쥔 락의 수, 라벨, 라벨을 둘 쪽)."""
    P = d.P

    def at(t):
        return x0 + 4 + (W - 6) * t

    d.text(x0 + 0.5, 25.6, title, size=11.5, ha="left")
    d.text(x0 + 0.5, Y0 + 3 * STEP + 1.3, "쥔 락의 수", size=9.5, color=P["dim"], ha="left")
    for t1, t2, name, fc in bands:
        d.ax.add_patch(Rectangle((at(t1), Y0), at(t2) - at(t1), 3 * STEP, facecolor=P[fc], edgecolor="none", zorder=1))
        d.text(at((t1 + t2) / 2), Y0 + 2.6 * STEP, name, size=10)
    d.arrow(at(0), Y0, at(1) + 2, Y0, color=P["edge"], lw=1.2)
    d.text(at(1) + 1.6, Y0 - 2.0, "시간", size=9.5, color=P["dim"], ha="right")
    for n in (0, 1, 2):
        d.text(at(0) - 1.4, Y0 + n * STEP, str(n), size=9.5, color=P["dim"], ha="right")
    xs, ys, level = [at(0)], [Y0], 0
    for t, n, label, side in events:
        xs += [at(t), at(t)]
        ys += [Y0 + level * STEP, Y0 + n * STEP]
        d.text(at(t) + (1.0 if side == "r" else -1.0), Y0 + (level + n) / 2 * STEP, label, size=9.5,
               ha="left" if side == "r" else "right")
        level = n
    d.ax.plot(xs + [at(1)], ys + [Y0 + level * STEP], color=P["accent"], lw=2.8, solid_joinstyle="miter", zorder=4)
    d.ax.plot([at(commit)] * 2, [Y0, Y0 + 3 * STEP], color=P["violet"], lw=1.6, ls="--", zorder=3)
    d.text(at(commit), Y0 + 3 * STEP + 1.3, "커밋", size=10, color=P["violet"])


def draw(d):
    panel(d, 1, "2단계 로킹", [(0.0, 0.44, "확장 단계", "green"), (0.44, 0.86, "축소 단계", "brown")],
          [(0.25, 1, "+ 민지네", "l"), (0.44, 2, "+ 초록", "l"), (0.62, 1, "- 민지네", "r"), (0.86, 0, "- 초록", "l")], 0.95)
    panel(d, 53, "엄격한 2단계 로킹", [(0.0, 0.44, "확장 단계", "green"), (0.44, 0.95, "모두 쥐고 있다", "gray")],
          [(0.25, 1, "+ 민지네", "l"), (0.44, 2, "+ 초록", "l"), (0.95, 0, "- 민지네, 초록", "l")], 0.95)


diagram("49-two-phase", draw, w=10, h=2.8, xmax=100, ymax=28)
