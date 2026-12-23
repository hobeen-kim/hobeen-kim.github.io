"""CH75 1절 DHCP 스누핑: 믿는 포트에서 온 서버 메시지만 넘긴다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 방화벽(진짜 DHCP 서버)
    d.box(8, 41, 30, 9, P["bg"], ec=P["accent"], lw=2.2)
    d.text(23, 47.2, "방화벽 (진짜 DHCP 서버)", size=11.5)
    d.text(23, 43.6, "192.168.30.1", size=11)
    # 스위치와 포트
    d.box(4, 19, 92, 13, P["chip"], ec=P["accent"], lw=2.2)
    d.text(50, 25.5, "스위치\n(DHCP 스누핑)", size=12, weight="bold")
    d.box(12, 26, 22, 5, P["blue"], ec=P["accent"], lw=2.2)
    d.text(23, 28.5, "24번 포트: 믿는다", size=11)
    d.box(12, 20, 22, 5, P["gray"])
    d.text(23, 22.5, "12번 포트: 안 믿는다", size=11)
    d.box(66, 20, 24, 5, P["gray"])
    d.text(78, 22.5, "15번 포트: 안 믿는다", size=11)
    # 단말
    d.box(8, 1, 30, 9, P["gray"])
    d.text(23, 7.2, "새 노트북", size=11.5)
    d.text(23, 3.6, "192.168.30.42", size=11)
    d.box(63, 1, 30, 9, P["brown"])
    d.text(78, 7.2, "공격자의 PC (가짜 서버)", size=11.5)
    d.text(78, 3.6, "192.168.30.66", size=11)
    # 흐름
    d.arrow(23, 40.6, 23, 31.6)
    d.text(25, 36.2, "OFFER, ACK", size=11, ha="left")
    d.arrow(23, 19.6, 23, 10.6)
    d.text(25, 15, "그대로 넘긴다", size=11, ha="left")
    d.arrow(78, 10.6, 78, 19.4, color=P["orange"])
    d.text(80, 15, "가짜 OFFER", size=11, ha="left")
    d.text(78, 28.5, "여기서 버린다", size=11.5, color=P["orange"], weight="bold")


diagram("75-dhcp-snooping", draw, w=10.5, h=5.4, ymax=52)
