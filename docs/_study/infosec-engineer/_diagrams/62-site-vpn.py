"""CH62 1절 본사와 출하장을 잇는 터널과, 터널 안팎에서 달라지는 패킷의 모양 (light/dark PNG)."""
from _common import diagram

YMAX = 50


def draw(d):
    P = d.P

    def packet(x, y, parts):
        for label, w, color in parts:
            d.box(x, y, w, 5.6, P[color], lw=1.2, r=0.01)
            d.text(x + w / 2, y + 2.8, label, size=10)
            x += w

    # 구간마다 패킷의 모양
    d.text(16, 48.2, "출하장 안", size=10.5, color=P["dim"])
    packet(3, 40, [("192.168.50.21이\n192.168.20.10에게", 18, "green"), ("내용", 8, "green")])
    d.text(50, 48.2, "인터넷 위", size=10.5, color=P["dim"])
    packet(31.6, 40, [("198.51.100.50이\n203.0.113.2에게", 17.4, "gray"), ("암호화한 원래 패킷", 19.4, "purple")])
    d.text(84, 48.2, "본사 안", size=10.5, color=P["dim"])
    packet(71, 40, [("192.168.50.21이\n192.168.20.10에게", 18, "green"), ("내용", 8, "green")])

    # 사이트 간 VPN
    d.box(1, 18.5, 31, 17.5, P["chip"])
    d.text(16.5, 33.6, "출하장 192.168.50.0/24", size=10.5)
    d.box(2.6, 21, 12.6, 8.6, P["gray"])
    d.text(8.9, 25.3, "출하장 PC\n192.168.50.21", size=10)
    d.box(18.2, 21, 12.6, 8.6, P["bg"], ec=P["accent"], lw=2.2)
    d.text(24.5, 25.3, "VPN 장비\n198.51.100.50", size=10)

    d.box(68, 18.5, 31, 17.5, P["chip"])
    d.text(83.5, 33.6, "본사 192.168.20.0/24", size=10.5)
    d.box(69.2, 21, 12.6, 8.6, P["bg"], ec=P["accent"], lw=2.2)
    d.text(75.5, 25.3, "방화벽\n203.0.113.2", size=10)
    d.box(84.8, 21, 12.6, 8.6, P["green"])
    d.text(91.1, 25.3, "db\n192.168.20.10", size=10)

    d.arrow(15.4, 25.3, 18.0, 25.3)
    d.box(31.2, 22.6, 37.6, 5.4, P["purple"], ec=P["accent"], lw=1.6)
    d.text(50, 25.3, "터널 (사이트 간 VPN)", size=10.5)
    d.text(50, 31.2, "인터넷", size=10.5, color=P["dim"])
    d.arrow(82.0, 25.3, 84.6, 25.3)

    # 원격 접속 VPN
    d.box(1, 2, 31, 11, P["chip"])
    d.text(7.4, 7.5, "소라의 집", size=10.5)
    d.box(14.6, 3.4, 16.2, 8.2, P["gray"])
    d.text(22.7, 7.5, "노트북\n(VPN 프로그램)", size=10)
    d.path([(31.0, 7.5), (75.5, 7.5), (75.5, 20.8)], color=P["accent"], lw=2.4)
    d.text(53, 10.0, "터널 (원격 접속 VPN)", size=10.5)


diagram("62-site-vpn", draw, w=11.4, h=5.7, ymax=YMAX)
