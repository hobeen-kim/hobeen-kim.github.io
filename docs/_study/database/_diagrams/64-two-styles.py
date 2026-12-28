"""64장 3절: 사가의 단계를 잇는 두 방법. 소식을 듣고 움직이는 쪽과 지휘자가 시키는 쪽 (light/dark PNG)."""
from _common import badge, diagram

W, H = 15, 6.4


def node(d, x, y, s, fc="purple", w=W, h=H, **kw):
    d.box(x, y, w, h, d.P[fc], **kw)
    d.text(x + w / 2, y + h / 2 - 0.1, s, size=10.5)


def draw(d):
    P = d.P
    # 왼쪽: 코레오그래피
    d.text(24, 37.4, "코레오그래피", size=11.5)
    ys = (27, 15.5, 4)
    for y, s in zip(ys, ("주문 서비스", "적립금 서비스", "결제 서비스")):
        node(d, 12, y, s)
    for n, (a, b, s) in enumerate(((0, 1, "주문이 들어왔다"), (1, 2, "적립금을 썼다"))):
        d.arrow(19.5, ys[a] - 0.4, 19.5, ys[b] + H + 0.4)
        d.text(21.5, (ys[a] + ys[b] + H) / 2, s, size=10, ha="left")
        badge(d, 19.5, ys[a] - 1.6, n + 1)
    d.path([(27.5, ys[2] + H / 2), (41, ys[2] + H / 2), (41, ys[0] + H / 2), (27.5, ys[0] + H / 2)])
    badge(d, 29.5, ys[2] + H / 2, 3)
    d.text(40.1, ys[1] + H / 2, "결제가\n되었다", size=10, ha="right")

    d.ax.plot([50, 50], [2, 39], color=P["edge"], lw=1.0, ls=":", zorder=1)

    # 오른쪽: 오케스트레이션
    d.text(75, 37.4, "오케스트레이션", size=11.5)
    xs = (52.5, 69.5, 86.5)
    w = 13
    node(d, 64, 25.6, "주문 처리 지휘자", fc="gray", w=24, ec=P["accent"], lw=2.2)
    for x, s in zip(xs, ("주문\n서비스", "적립금\n서비스", "결제\n서비스")):
        node(d, x, 4, s, w=w, h=7)
    for n, (x, x0, s) in enumerate(zip(xs, (67, 76, 85), ("주문을 적어라", "5,000원을 빼라", "결제해라"))):
        d.arrow(x0, 25.2, x + w / 2, 11.4)
        badge(d, x0 + (x + w / 2 - x0) * 0.14, 25.2 - 13.8 * 0.14, n + 1)
    for x, s in ((60.6, "주문을\n적어라"), (77.4, "5,000원을\n빼라"), (93, "결제해라")):
        d.text(x, 17.8, s, size=10, ha={60.6: "right", 77.4: "left", 93: "left"}[x])


diagram("64-two-styles", draw, w=10.2, h=4.0, xmax=102, ymax=40)
