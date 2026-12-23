"""CH17 2절 접근통제의 네 걸음과, 준호의 기록에서 걸음마다 남은 것 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 35
W, GAP = 21.6, 3.8
STEPS = [
    ("식별", "누구라고 하는가", "user=junho"),
    ("인증", "정말 그 사람인가", "비밀번호와\n휴대폰 확인"),
    ("인가", "이 일을 해도 되는가", "view는 ok\nexport는 denied"),
    ("책임추적성", "누가 했는지 되짚나", "세 줄의 기록"),
]
SPANS = [(0, 1, "들어올 때 한 번"), (2, 2, "무언가를 하려고 할 때마다"), (3, 3, "일이 지나간 뒤")]


def draw(d):
    P, ax = d.P, d.ax
    xs = [1.0 + i * (W + GAP) for i in range(4)]
    for a, b, label in SPANS:
        x1, x2 = xs[a], xs[b] + W
        ax.plot([x1, x1, x2, x2], [29.2, 30.4, 30.4, 29.2], color=P["dim"], lw=1.3)
        d.text((x1 + x2) / 2, 32.6, label, size=SIZE - 0.5, color=P["dim"])
    for i, (x, (name, ask, seen)) in enumerate(zip(xs, STEPS)):
        cx = x + W / 2
        d.box(x, 15.8, W, 11.6, P["purple"])
        d.text(cx, 23.8, name, size=SIZE + 1.5, weight="bold")
        d.text(cx, 19.2, ask, size=SIZE - 0.5)
        if i < 3:
            d.arrow(x + W + 0.2, 21.6, xs[i + 1] - 0.2, 21.6)
        ax.plot([cx, cx], [11.6, 15.6], color=P["edge"], lw=1.2, zorder=1)
        d.box(x, 2.0, W, 9.4, P["chip"])
        d.text(cx, 6.7, seen, size=SIZE - 0.5)


diagram("17-four-steps", draw, w=9.6, h=YMAX * 0.108, ymax=YMAX)
