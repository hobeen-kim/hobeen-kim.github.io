"""CH18 3절 S/Key의 해시 사슬: 만드는 차례와 쓰는 차례가 거꾸로다 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 27
W, H, Y = 14.6, 8.0, 10.4
NODES = [("비밀 문구", "", "gray"), ("h1", "320f5e8e...", "purple"), ("h2", "e519d1c8...", "purple"),
         ("h3", "0da43dd9...", "purple"), ("h4", "2200be1d...", "blue")]
USES = {1: "세 번째 로그인", 2: "두 번째 로그인", 3: "첫 로그인", 4: "서버에 등록"}


def draw(d):
    P = d.P
    gap = (98.0 - len(NODES) * W) / (len(NODES) - 1)
    xs = [1.0 + i * (W + gap) for i in range(len(NODES))]
    for i, (x, (name, value, color)) in enumerate(zip(xs, NODES)):
        cx = x + W / 2
        d.box(x, Y, W, H, P[color])
        d.text(cx, Y + (5.6 if value else H / 2), name, size=SIZE, weight="bold")
        if value:
            d.text(cx, Y + 2.4, value, size=SIZE - 1)
        if i:
            d.arrow(xs[i - 1] + W, Y + H / 2, x, Y + H / 2, color=P["edge"])
        if i in USES:
            d.text(cx, Y - 2.4, USES[i], size=SIZE - 0.5, color=P["dim"])
    d.arrow(xs[0], 23.0, xs[-1] + W, 23.0, color=P["edge"], lw=1.4)
    d.text(50, 25.2, "만드는 차례: 해시를 한 번씩 더 돌린다", size=SIZE - 0.5, color=P["dim"])
    d.arrow(xs[-1] + W, 4.4, xs[1], 4.4, lw=2.2)
    d.text((xs[1] + xs[-1] + W) / 2, 2.0, "쓰는 차례: 거꾸로", size=SIZE - 0.5, color=P["dim"])


diagram("18-skey-chain", draw, w=9.8, h=YMAX * 0.106, ymax=YMAX)
