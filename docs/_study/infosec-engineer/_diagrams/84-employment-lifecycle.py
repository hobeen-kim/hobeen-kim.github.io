"""CH84 1절 들어올 때부터 나갈 때까지 네 때와 할 일 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 33
W, GAP, X0 = 22, 3.2, 1.2
STAGES = [
    ("들어올 때", "blue", ["보안 서약서를 받는다", "일하기 전에 가르친다", "필요한 권한만 준다"]),
    ("일하는 동안", "blue", ["해마다 다시 가르친다", "주요 직무자를 적는다", "명단을 고친다"]),
    ("자리를 옮길 때", "purple", ["옛 권한을 거둔다", "새 권한을 준다", "명단을 고친다"]),
    ("나갈 때", "purple", ["계정과 카드를 막는다", "장비를 돌려받는다", "비밀유지 서약서를 받는다"]),
]


def draw(d):
    P, ax = d.P, d.ax
    xs = [X0 + i * (W + GAP) for i in range(4)]
    for x, (name, color, jobs) in zip(xs, STAGES):
        d.box(x, 25.6, W, 5.6, P[color])
        d.text(x + W / 2, 28.4, name, size=SIZE + 1, weight="bold")
        d.box(x, 8.4, W, 15.0, P["chip"], lw=1.1)
        for k, job in enumerate(jobs):
            d.text(x + W / 2, 20.2 - k * 4.3, job, size=SIZE)
    for x in xs[:-1]:
        d.arrow(x + W + 0.2, 28.4, x + W + GAP - 0.2, 28.4)

    for left, right, name in ((xs[0], xs[1] + W, "약속하고 가르친다"), (xs[2], xs[3] + W, "준 것을 거둔다")):
        ax.plot([left, left, right, right], [6.4, 5.2, 5.2, 6.4], color=P["accent"], lw=1.6)
        d.text((left + right) / 2, 2.6, name, size=SIZE + 0.5, color=P["accent"], weight="bold")


diagram("84-employment-lifecycle", draw, w=9.6, h=YMAX * 0.108, ymax=YMAX)
