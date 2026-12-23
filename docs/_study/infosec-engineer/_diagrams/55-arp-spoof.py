"""CH55 1절 ARP 스푸핑: 두 쪽의 ARP 캐시가 바뀌어 통신이 공격자의 PC를 거친다 (light/dark PNG)."""
from _common import diagram

SIZE = 11


def draw(d):
    P = d.P
    # 소라의 PC와 게이트웨이. 상자 아래 칸이 저마다 가진 ARP 캐시다
    ends = [
        (1.0, "소라의 PC", "192.168.30.11", "...:11", "192.168.30.1", P["gray"], None),
        (65.0, "방화벽(게이트웨이)", "192.168.30.1", "...:01", "192.168.30.11", P["bg"], P["accent"]),
    ]
    for x, name, addr, mac, peer, fc, ec in ends:
        d.box(x, 31.0, 34.0, 12.4, fc, ec=ec, lw=2.0 if ec else 1.4)
        d.text(x + 17, 39.8, name, size=SIZE + 0.5, weight="bold")
        d.text(x + 17, 34.8, f"{addr}   {mac}", size=SIZE)
        d.box(x, 19.4, 34.0, 10.4, P["chip"])
        d.text(x + 17, 27.2, "ARP 캐시", size=SIZE - 0.5, color=P["dim"])
        d.text(x + 3.0, 22.6, peer, size=SIZE, ha="left")
        d.text(x + 31.0, 22.6, "...:66", size=SIZE, color=P["orange"], ha="right", weight="bold")
    d.box(33.0, 1.0, 34.0, 11.6, P["brown"], ec=P["orange"], lw=2.0)
    d.text(50, 9.0, "공격자의 PC", size=SIZE + 0.5, weight="bold")
    d.text(50, 4.6, "192.168.30.66   ...:66", size=SIZE)
    # 원래 길
    d.ax.plot([36.0, 64.0], [37.2, 37.2], color=P["edge"], lw=1.6, ls=(0, (4, 4)), zorder=2)
    d.text(50, 39.6, "원래 길", size=SIZE - 0.5, color=P["dim"])
    # 실제로 가는 길
    d.path([(18, 18.8), (18, 6.8), (32.4, 6.8)], color=P["orange"], lw=2.2)
    d.path([(67.6, 6.8), (82, 6.8), (82, 18.8)], color=P["orange"], lw=2.2)
    d.text(17.0, 11.4, "실제로 가는 길", size=SIZE - 0.5, color=P["orange"], ha="right")


diagram("55-arp-spoof", draw, w=10.4, h=4.7, ymax=45)
