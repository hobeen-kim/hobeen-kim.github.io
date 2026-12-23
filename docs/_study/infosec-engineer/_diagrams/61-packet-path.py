"""CH61 1절 패킷이 지나는 다섯 체인과 갈림길 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 42
LOW, HIGH, H = 5.0, 27.0, 10.0


def draw(d):
    P = d.P

    def chain(x, y, w, name, table, nat=False):
        d.box(x, y, w, H, P["blue"] if nat else P["bg"], ec=None if nat else P["accent"], lw=1.4 if nat else 2.4)
        d.text(x + w / 2, y + 6.4, name, size=SIZE, weight="bold")
        d.text(x + w / 2, y + 3.0, table, size=SIZE - 1)

    def plain(x, y, w, label, color):
        d.box(x, y, w, H, P[color])
        d.text(x + w / 2, y + H / 2, label, size=SIZE)

    mid, top = LOW + H / 2, HIGH + H / 2
    plain(0.8, LOW, 9.4, "들어온\n패킷", "chip")
    chain(14.0, LOW, 17.0, "PREROUTING", "nat: DNAT", nat=True)
    plain(34.8, LOW, 14.4, "목적지가\n이 서버인가", "gray")
    chain(53.0, LOW, 13.6, "FORWARD", "filter")
    chain(70.4, LOW, 17.6, "POSTROUTING", "nat: SNAT", nat=True)
    plain(91.8, LOW, 7.6, "나가는\n패킷", "chip")
    chain(35.2, HIGH, 13.6, "INPUT", "filter")
    plain(53.0, HIGH, 13.6, "이 서버의\n프로그램", "gray")
    chain(72.4, HIGH, 13.6, "OUTPUT", "filter")

    for x1, x2 in ((10.2, 14.0), (31.0, 34.8), (49.2, 53.0), (66.6, 70.4), (88.0, 91.8)):
        d.path([(x1 + 0.2, mid), (x2 - 0.1, mid)], lw=2.0)
    for x1, x2 in ((48.8, 53.0), (66.6, 72.4)):
        d.path([(x1 + 0.2, top), (x2 - 0.1, top)], lw=2.0)
    d.path([(42.0, LOW + H + 0.2), (42.0, HIGH - 0.2)], lw=2.0)
    d.path([(79.2, HIGH - 0.2), (79.2, LOW + H + 0.3)], lw=2.0)
    d.text(43.6, 21.0, "예", size=SIZE, color=P["dim"], ha="left")
    d.text(51.1, 2.4, "아니요", size=SIZE, color=P["dim"])


diagram("61-packet-path", draw, w=11.4, h=YMAX * 0.114, ymax=YMAX)
