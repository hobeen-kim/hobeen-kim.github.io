"""CH65 2절 사진 서비스의 VPC와 서브넷 셋 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 50.4, 98, 6.4, P["chip"])
    d.text(3, 53.6, "인터넷", size=12, weight="bold", ha="left")
    d.box(1, 1.2, 98, 37.6, P["chip"], ec=P["accent"], lw=2.2)
    d.text(39, 35.8, "VPC  10.20.0.0/16", size=12, weight="bold", ha="left")
    d.box(14, 39.6, 20, 5.6, P["bg"], ec=P["accent"], lw=2.0)
    d.text(24, 42.4, "인터넷 게이트웨이", size=11)
    for x, w, indent, name, net in (
        (3, 32, 6, "web-a (공용)", "10.20.1.0/24"),
        (38, 28, 2, "app-a (사설)", "10.20.11.0/24"),
        (69, 28, 2, "db-a (사설)", "10.20.21.0/24"),
    ):
        d.box(x, 2.8, w, 30.0, P["bg"])
        d.text(x + indent, 30.2, name, size=11.5, weight="bold", ha="left")
        d.text(x + indent, 27.2, net, size=11, color=P["accent"], ha="left")
    d.box(9, 15.4, 23, 8.0, P["blue"])
    d.text(20.5, 19.4, "사진 서버 photo\n10.20.1.15", size=11)
    d.box(9, 4.4, 23, 8.0, P["bg"], ec=P["accent"], lw=2.0)
    d.text(20.5, 8.4, "NAT 게이트웨이", size=11)
    d.box(40, 4.4, 24, 8.0, P["blue"])
    d.text(52, 8.4, "작업 서버 resize\n10.20.11.20", size=11)
    d.box(71, 4.4, 24, 8.0, P["green"])
    d.text(83, 8.4, "사진 목록 DB\n10.20.21.30", size=11)
    d.arrow(24, 45.4, 24, 50.2, style="<|-|>", lw=1.6)
    d.arrow(28.5, 39.4, 28.5, 23.7, style="<|-|>", lw=1.6)
    d.arrow(39.7, 8.4, 32.3, 8.4, lw=1.6, ls="--")
    d.path([(8.7, 8.4), (5.8, 8.4), (5.8, 42.4), (13.7, 42.4)], lw=1.6, ls="--")
    d.text(52, 18.4, "안에서 거는\n접속만 나간다", size=11, color=P["dim"])
    d.text(83, 18.4, "인터넷으로 가는\n길이 없다", size=11, color=P["dim"])


diagram("65-vpc", draw, w=11, h=6.3, ymax=58)
