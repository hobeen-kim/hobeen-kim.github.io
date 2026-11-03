"""24장: SAGA. 로컬 트랜잭션을 차례로 커밋하고, 실패하면 보상 트랜잭션을 역순으로 실행한다."""
from _common import diagram


def step(d, x, y, w, h, svc, action, fc, ec=None, lw=1.4):
    P = d.P
    d.box(x, y, w, h, fc, ec=ec, lw=lw)
    d.text(x + w / 2, y + h - 3.0, svc, size=9.5, color=P["dim"])
    d.text(x + w / 2, y + 3.6, action, size=11)


def draw(d):
    P = d.P
    W, H = 22, 10.5
    xs = [16, 45, 74]
    yt, yb = 25, 4

    d.text(7, yt + H / 2, "실행\n(단계마다\n바로 커밋)", size=9.5, color=P["dim"])
    d.text(7, yb + H / 2, "보상\n(역순으로\n되돌림)", size=9.5, color=P["dim"])

    step(d, xs[0], yt, W, H, "주문 서비스", "T1 주문 생성", P["blue"])
    step(d, xs[1], yt, W, H, "결제 서비스", "T2 결제", P["blue"])
    step(d, xs[2], yt, W, H, "재고 서비스", "T3 재고 차감", P["gray"], ec=P["orange"], lw=2.2)
    d.text(xs[2] + W / 2, yt + H + 2.2, "실패: 재고 부족", size=10, color=P["orange"])

    d.arrow(xs[0] + W + 0.3, yt + H / 2, xs[1] - 0.3, yt + H / 2)
    d.arrow(xs[1] + W + 0.3, yt + H / 2, xs[2] - 0.3, yt + H / 2)

    step(d, xs[1], yb, W, H, "결제 서비스", "C2 결제 취소", P["brown"])
    step(d, xs[0], yb, W, H, "주문 서비스", "C1 주문 취소", P["brown"])

    # T3 실패 → C2 → C1
    d.arrow(xs[2] + W / 2, yt - 0.3, xs[1] + W + 0.3, yb + H / 2, color=P["orange"], rad=-0.25)
    d.arrow(xs[1] - 0.3, yb + H / 2, xs[0] + W + 0.3, yb + H / 2, color=P["orange"])


diagram("24-saga", draw, w=12, h=5.0, ymax=41.67)
