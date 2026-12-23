"""CH38 3절 권한 정책이 여럿일 때 판단하는 차례 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    top, h = 20.0, 10.0
    mid = top + h / 2
    d.box(1, top, 17, h, P["gray"])
    d.text(9.5, mid, "요청\n(누가, 무엇을, 어디에)", size=11)
    d.box(28, top, 21, h, P["purple"])
    d.text(38.5, mid, "맞는 Deny가\n하나라도 있나", size=12)
    d.box(59, top, 19, h, P["purple"])
    d.text(68.5, mid, "맞는 Allow가\n있나", size=12)
    d.box(87, top, 12, h, P["blue"], ec=P["accent"], lw=2.4)
    d.text(93, mid, "허용", size=12.5)
    d.box(28, 2, 21, 8.5, P["chip"], ec=P["orange"], lw=2.4)
    d.text(38.5, 6.25, "거부\n(명시적 거부)", size=12)
    d.box(59, 2, 19, 8.5, P["chip"], ec=P["orange"], lw=2.4)
    d.text(68.5, 6.25, "거부\n(암묵적 거부)", size=12)
    d.arrow(18.4, mid, 27.8, mid)
    d.arrow(49.4, mid, 58.8, mid)
    d.arrow(78.4, mid, 86.8, mid)
    d.arrow(38.5, top - 0.3, 38.5, 10.8, color=P["orange"])
    d.arrow(68.5, top - 0.3, 68.5, 10.8, color=P["orange"])
    d.text(54, mid + 2.2, "아니요", size=11)
    d.text(82.6, mid + 2.2, "예", size=11)
    d.text(41.2, 15.4, "예", size=11)
    d.text(72.8, 15.4, "아니요", size=11)


diagram("38-policy-order", draw, w=10.5, h=3.4, ymax=32)
