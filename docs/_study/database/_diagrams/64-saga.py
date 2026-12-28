"""64장 3절: 주문, 적립금, 카드로 이어지는 사가. 카드가 거절되면 거꾸로 돌며 갚는다 (light/dark PNG)."""
from _common import badge, diagram

W, H = 25, 8.6
XS = [2, 37, 72]


def draw(d):
    P = d.P
    for x, name in zip(XS, ("주문 DB", "적립금 DB", "카드 회사")):
        d.box(x - 1.6, 3, W + 3.2, 34.6, P["chip"], lw=1.0)
        d.text(x + W / 2, 34.4, name, size=10.5, color=P["dim"])

    top, low = 21.4, 6.4
    for i, (x, s) in enumerate(zip(XS, ("주문을 적는다\n(pending)", "5,000원을 뺀다", "115,000원을 결제한다"))):
        bad = i == 2
        d.box(x, top, W, H, P["bg"] if bad else P["blue"], ec=P["orange"] if bad else None, lw=2.0 if bad else 1.3)
        d.text(x + W / 2, top + H / 2, s, size=10.5)
        badge(d, x, top + H, i + 1)
    d.text(XS[2] + W / 2, top - 2.6, "한도 초과로 거절", size=10, color=P["orange"])
    for i in (1, 0):
        s = ("주문을 취소한다\n(canceled)", "5,000원을 돌려준다")[i]
        d.box(XS[i], low, W, H, P["blue"], ec=P["accent"], lw=2.2)
        d.text(XS[i] + W / 2, low + H / 2, s, size=10.5)
        badge(d, XS[i], low + H, 5 - i)

    for i in (0, 1):
        d.arrow(XS[i] + W + 0.4, top + H / 2, XS[i + 1] - 0.4, top + H / 2, color=P["edge"])
    mid = XS[2] + W / 2
    d.path([(mid, top - 4.4), (mid, low + H / 2), (XS[1] + W + 0.4, low + H / 2)])
    d.arrow(XS[1] - 0.4, low + H / 2, XS[0] + W + 0.4, low + H / 2)


diagram("64-saga", draw, w=9.9, h=3.9, xmax=99, ymax=39)
