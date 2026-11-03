"""20장 그림: 2단계 로킹(2PL). 기본 2PL과 엄격한 2PL에서 쥔 락 수가 시간에 따라 변하는 모습."""
from _common import diagram

Y0 = 9      # 락 0개의 높이
STEP = 7    # 락 1개당 높이


def steps_line(d, x0, w, events, color):
    """events: [(시각 비율, 락 수)]. 계단 모양 선을 그린다."""
    xs, ys = [], []
    level = 0
    xs.append(x0 + 0.04 * w)
    ys.append(Y0)
    for t, n in events:
        x = x0 + t * w
        xs += [x, x]
        ys += [Y0 + level * STEP, Y0 + n * STEP]
        level = n
    xs.append(x0 + 0.97 * w)
    ys.append(Y0 + level * STEP)
    d.ax.plot(xs, ys, color=color, lw=2.6, solid_joinstyle="miter", zorder=4)


def axes(d, x0, w):
    P = d.P
    d.arrow(x0 + 0.02 * w, Y0, x0 + w, Y0, color=P["edge"], lw=1.2)
    d.arrow(x0 + 0.02 * w, Y0, x0 + 0.02 * w, Y0 + 3.9 * STEP, color=P["edge"], lw=1.2)
    d.text(x0 + w, Y0 - 2.4, "시간", size=10, color=P["dim"], ha="right")
    d.text(x0 + 0.02 * w + 1, Y0 + 3.9 * STEP + 0.6, "쥔 락 수", size=10,
           color=P["dim"], ha="left", va="bottom")
    for n in (1, 2, 3):
        d.text(x0 + 0.02 * w - 0.8, Y0 + n * STEP, str(n), size=9, color=P["dim"], ha="right")


def band(d, x0, w, t1, t2, fc, label):
    P = d.P
    d.box(x0 + t1 * w, Y0 + 0.3, (t2 - t1) * w, 3.45 * STEP, fc, ec=fc, lw=0, r=0.0, alpha=0.75)
    d.text(x0 + (t1 + t2) / 2 * w, Y0 + 3.45 * STEP - 1.6, label, size=10.5, color=P["dim"])


def draw(d):
    P = d.P
    w = 43
    # (가) 기본 2PL
    x0 = 3
    d.text(x0 + w / 2, 45.5, "(가) 기본 2PL", size=12.5)
    band(d, x0, w, 0.06, 0.37, P["green"], "확장 단계")
    band(d, x0, w, 0.37, 0.82, P["brown"], "수축 단계")
    axes(d, x0, w)
    steps_line(d, x0, w, [(0.13, 1), (0.25, 2), (0.37, 3), (0.55, 2), (0.66, 1), (0.77, 0)],
               P["accent"])
    for t, lab, n in [(0.13, "+A", 1), (0.25, "+B", 2), (0.37, "+C", 3)]:
        d.text(x0 + t * w - 1.2, Y0 + n * STEP - 3.4, lab, size=9.5, color=P["text"], ha="right")
    for t, lab, n in [(0.55, "-A", 2), (0.66, "-B", 1), (0.77, "-C", 0)]:
        d.text(x0 + t * w + 1.0, Y0 + n * STEP + 3.6, lab, size=9.5, color=P["text"], ha="left")
    lp = x0 + 0.37 * w
    d.ax.plot([lp], [Y0 + 3 * STEP], "o", color=P["orange"], ms=8, zorder=6)
    d.text(lp, Y0 + 3.45 * STEP + 2.0, "락 포인트", size=10, color=P["orange"])
    cm = x0 + 0.9 * w
    d.ax.plot([cm, cm], [Y0, Y0 + 2.4 * STEP], color=P["violet"], lw=1.6, ls="--", zorder=3)
    d.text(cm, Y0 + 2.4 * STEP + 1.3, "커밋", size=10, color=P["violet"])

    # (나) 엄격한 2PL
    x0 = 54
    d.text(x0 + w / 2, 45.5, "(나) 엄격한 2PL", size=12.5)
    band(d, x0, w, 0.06, 0.37, P["green"], "확장 단계")
    band(d, x0, w, 0.37, 0.82, P["gray"], "락 유지")
    axes(d, x0, w)
    steps_line(d, x0, w, [(0.13, 1), (0.25, 2), (0.37, 3), (0.82, 0)], P["accent"])
    for t, lab, n in [(0.13, "+A", 1), (0.25, "+B", 2), (0.37, "+C", 3)]:
        d.text(x0 + t * w - 1.2, Y0 + n * STEP - 3.4, lab, size=9.5, color=P["text"], ha="right")
    lp = x0 + 0.37 * w
    d.ax.plot([lp], [Y0 + 3 * STEP], "o", color=P["orange"], ms=8, zorder=6)
    d.text(lp, Y0 + 3.45 * STEP + 2.0, "락 포인트", size=10, color=P["orange"])
    cm = x0 + 0.82 * w
    d.ax.plot([cm, cm], [Y0 + 3.05 * STEP, Y0 + 3.75 * STEP], color=P["violet"], lw=1.6, ls="--", zorder=3)
    d.text(cm, Y0 + 3.75 * STEP + 1.3, "커밋", size=10, color=P["violet"])
    d.text(cm + 1.0, Y0 + 1.5 * STEP, "A, B, C\n한꺼번에\n해제", size=9.5,
           color=P["violet"], ha="left")
    d.ax.plot([50.5, 50.5], [4, 47], color=P["edge"], lw=0.8, ls=":")


diagram("20-two-phase-locking", draw, w=12, h=5.0, xmax=100, ymax=49)
