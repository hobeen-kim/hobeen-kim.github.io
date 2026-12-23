"""CH02 5절 새싹농장 전산망. 이름과 주소는 집필 지침의 "새싹농장 전산망" 표와 같다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 78
NODE_H, STEP = 6.0, 7.0
# (구역, 대역, 왼쪽, 폭, [(이름, 주소, 하는 일, 색)])
ZONES = [
    ("DMZ", "192.168.10.0/24", 1.0, 26.0, [
        ("web", "192.168.10.10", "주문 사이트", "blue"),
        ("mail", "192.168.10.20", "메일", "blue"),
        ("ns", "192.168.10.30", "DNS", "blue"),
        ("ftp", "192.168.10.40", "파일 전송", "blue")]),
    ("내부 서버망", "192.168.20.0/24", 29.0, 26.0, [
        ("dc", "192.168.20.5", "윈도우 도메인 서버", "purple"),
        ("db", "192.168.20.10", "회원과 주문 DB", "green"),
        ("file", "192.168.20.20", "윈도우 파일 서버", "green"),
        ("log", "192.168.20.30", "로그 서버", "blue")]),
    ("사무실", "192.168.30.0/24", 57.0, 20.0, [
        ("소라의 PC", "192.168.30.11", "", "gray"),
        ("직원 PC", "", "", "gray")]),
    ("농장 현장", "192.168.40.0/24", 79.0, 20.0, [
        ("무선 공유기", "", "", "gray"),
        ("온습도 센서", "", "", "gray"),
        ("카메라", "", "", "gray")]),
]
PUBLIC = [("웹", "203.0.113.10"), ("메일", "203.0.113.20"), ("DNS", "203.0.113.30"), ("FTP", "203.0.113.40")]
ZONE_TOP, ZONE_H = 39.0, 38.0


def draw(d):
    P = d.P

    def line(x, y1, y2):
        d.ax.plot([x, x], [y1, y2], color=P["dim"], lw=1.6, zorder=1)

    # 인터넷
    d.box(1, 67.6, 98, 9.4, P["chip"])
    d.text(3.4, 72.3, "인터넷", size=SIZE + 1, weight="bold", ha="left")
    d.box(24, 69.0, 20, 6.6, P["gray"])
    d.text(34, 72.3, "민지 (고객)", size=SIZE)
    d.box(62, 69.0, 23, 6.6, P["brown"])
    d.text(73.5, 73.7, "공격자", size=SIZE)
    d.text(73.5, 70.9, "198.51.100.23", size=SIZE)

    # 바깥
    d.box(1, 53.6, 98, 9.8, P["chip"])
    d.text(3.4, 60.0, "바깥", size=SIZE + 1, weight="bold", ha="left")
    d.text(3.4, 56.9, "203.0.113.0/24", size=SIZE, color=P["accent"], ha="left")
    d.box(24, 55.2, 20, 6.6, P["bg"])
    d.text(34, 59.9, "라우터", size=SIZE)
    d.text(34, 57.1, "203.0.113.1", size=SIZE)
    d.box(49.6, 55.2, 47.4, 6.6, P["bg"])
    d.text(73.3, 60.4, "밖에서 보이는 주소", size=SIZE - 0.5, color=P["dim"])
    for i, (name, addr) in enumerate(PUBLIC):
        cx = 55.6 + i * 11.8
        d.text(cx, 57.9, name, size=SIZE - 0.5)
        d.text(cx, 56.2, addr, size=SIZE - 0.5)
    line(34, 62.0, 67.4)
    line(34, 49.6, 55.0)

    # 방화벽
    d.box(1, 44.0, 98, 5.6, P["bg"], ec=P["accent"], lw=2.2)
    d.text(50, 46.8, "방화벽", size=SIZE + 1, color=P["accent"], weight="bold")

    for name, net, x, w, nodes in ZONES:
        cx = x + w / 2
        line(cx, ZONE_TOP, 43.8)
        d.box(x, ZONE_TOP - ZONE_H, w, ZONE_H, P["chip"])
        d.text(cx, ZONE_TOP - 2.6, name, size=SIZE + 1, weight="bold")
        d.text(cx, ZONE_TOP - 5.8, net, size=SIZE, color=P["accent"])
        for i, (node, addr, role, color) in enumerate(nodes):
            y = ZONE_TOP - 9.0 - NODE_H - i * STEP
            d.box(x + 1.2, y, w - 2.4, NODE_H, P[color])
            if role:
                d.text(x + 2.6, y + 4.2, node, size=SIZE + 0.5, weight="bold", ha="left")
                d.text(x + w - 2.6, y + 4.2, addr, size=SIZE, ha="right")
                d.text(x + 2.6, y + 1.7, role, size=SIZE - 1, color=P["text"], ha="left")
            elif addr:
                d.text(cx, y + 4.3, node, size=SIZE)
                d.text(cx, y + 1.7, addr, size=SIZE)
            else:
                d.text(cx, y + NODE_H / 2, node, size=SIZE)


diagram("02-network", draw, w=10.4, h=YMAX * 0.1, ymax=YMAX)
