"""CH87 1절 변경 관리의 일곱 걸음과 되돌리는 길 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 30
W, H, GAP, X0, Y = 11.4, 7.4, 3.2, 0.7, 14.0
STEPS = [("요청", "gray"), ("영향 분석", "gray"), ("되돌리는\n방법", "gray"), ("승인", "purple"),
         ("작업", "blue"), ("확인", "green"), ("문서와\n이력", "green")]


def draw(d):
    P, ax = d.P, d.ax
    xs = [X0 + i * (W + GAP) for i in range(len(STEPS))]
    for i, (x, (name, color)) in enumerate(zip(xs, STEPS)):
        d.box(x, Y, W, H, P[color])
        d.text(x + W / 2, Y + H / 2, name, size=SIZE, weight="bold")
        if i:
            d.arrow(x - GAP + 0.2, Y + H / 2, x - 0.2, Y + H / 2, lw=1.8)

    # 영향 분석과 확인은 같은 셋을 본다
    for i in (1, 5):
        d.text(xs[i] + W / 2, 10.4, "성능, 업무, 보안", size=SIZE - 0.5, color=P["accent"], weight="bold")

    # 어긋나면 되돌린다
    a, b = xs[5] + W / 2, xs[4] + W / 2
    ax.plot([a, a, b, b], [Y + H + 0.3, 25.2, 25.2, 24.0], color=P["orange"], lw=1.8, ls="--", zorder=4)
    d.arrow(b, 24.4, b, Y + H, color=P["orange"])
    d.text((a + b) / 2, 27.4, "어긋나면 되돌린다", size=SIZE - 0.3, color=P["orange"])

    for left, right, name in ((xs[0], xs[3] + W, "바꾸기 전"), (xs[5], xs[6] + W, "바꾼 다음")):
        ax.plot([left, left, right, right], [7.4, 6.2, 6.2, 7.4], color=P["dim"], lw=1.4)
        d.text((left + right) / 2, 3.4, name, size=SIZE, color=P["dim"])


diagram("87-change-flow", draw, w=9.8, h=YMAX * 0.108, ymax=YMAX)
