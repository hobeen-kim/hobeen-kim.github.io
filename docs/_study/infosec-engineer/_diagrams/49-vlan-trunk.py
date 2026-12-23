"""CH49 3절 SW1의 액세스 포트와 트렁크. 트렁크에서는 프레임마다 VLAN 번호를 적은 태그가 붙는다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5


def draw(d):
    P = d.P
    # 단말
    hosts = [
        (33.0, "소라의 PC", "192.168.30.11", "Gi1/0/11", 30),
        (24.6, "직원 PC", "", "Gi1/0/12", 30),
        (9.0, "무선 공유기", "카메라, 휴대폰", "Gi1/0/13", 40),
    ]
    tone = {30: P["green"], 40: P["purple"]}
    line = {30: P["accent"], 40: P["violet"]}
    # 스위치
    d.box(35, 2.4, 22, 38.4, P["chip"], ec=P["accent"], lw=2.0)
    d.text(46, 43.4, "스위치 SW1", size=SIZE + 0.5)
    for vlan, y, name in ((30, 23.0, "VLAN 30 (office)"), (40, 3.6, "VLAN 40 (farm)")):
        d.box(36.2, y, 19.6, 16.6, tone[vlan])
        d.text(46, y + 8.3, name.replace(" (", "\n("), size=SIZE)
    for y, name, addr, port, vlan in hosts:
        d.box(1, y, 19, 5.8, P["gray"])
        if addr:
            d.text(10.5, y + 4.1, name, size=SIZE)
            d.text(10.5, y + 1.6, addr, size=SIZE - 1)
        else:
            d.text(10.5, y + 2.9, name, size=SIZE)
        d.ax.plot([20.4, 35.8], [y + 2.9, y + 2.9], color=line[vlan], lw=1.8, zorder=3)
        d.text(28, y + 4.6, port, size=SIZE - 1.5, color=P["dim"])
    # 트렁크
    d.box(84, 12.6, 15, 18, P["bg"], ec=P["accent"], lw=2.0)
    d.text(91.5, 25.8, "방화벽", size=SIZE)
    d.text(91.5, 21.0, "192.168.30.1", size=SIZE - 1)
    d.text(91.5, 17.4, "192.168.40.1", size=SIZE - 1)
    d.ax.plot([57.4, 83.6], [21.6, 21.6], color=P["text"], lw=3.4, zorder=2)
    d.text(70.5, 18.6, "트렁크 (Gi1/0/24)", size=SIZE)
    for x, y, vlan in ((60.0, 24.0, 30), (71.4, 24.0, 40)):
        d.box(x, y, 4.6, 4.2, P["bg"], ec=line[vlan], lw=1.8)
        d.text(x + 2.3, y + 2.1, str(vlan), size=SIZE - 0.5, color=line[vlan])
        d.box(x + 4.6, y, 5.4, 4.2, P["gray"])
        d.text(x + 7.3, y + 2.1, "프레임", size=SIZE - 2)


diagram("49-vlan-trunk", draw, w=10.6, h=4.7, ymax=45.6)
