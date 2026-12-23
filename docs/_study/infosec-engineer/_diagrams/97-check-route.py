"""CH97 3절 전산망에 얹은 점검 순서. 상자의 이름과 주소와 색은 02-network.py와 같다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 58
NODE_H, STEP = 6.4, 7.5
# (이름, 주소, 볼 것, 색, 차례). 차례가 0이면 이번에 깊이 보지 않는 곳
ZONES = [
    ("DMZ", "192.168.10.0/24", 1.0, 34.0, [
        ("web", "192.168.10.10", "업로드 폴더", "blue", 3),
        ("mail", "192.168.10.20", "계정", "blue", 4),
        ("ns", "192.168.10.30", "", "blue", 0),
        ("ftp", "192.168.10.40", "서비스", "blue", 5)]),
    ("내부 서버망", "192.168.20.0/24", 37.0, 34.0, [
        ("dc", "192.168.20.5", "감사 정책과 원격 데스크톱", "purple", 6),
        ("db", "192.168.20.10", "SSH", "green", 7),
        ("file", "192.168.20.20", "", "green", 0),
        ("log", "192.168.20.30", "파일 권한", "blue", 8)]),
]
ZONE_TOP, ZONE_H = 39.6, 38.6


def draw(d):
    P, ax = d.P, d.ax

    def badge(x, y, n):
        ax.plot([x], [y], marker="o", ms=17, color=P["accent"], zorder=6)
        ax.text(x, y - 0.1, str(n), fontsize=SIZE + 0.5, color=P["bg"], fontweight="bold",
                ha="center", va="center", zorder=7)

    def line(x, y1, y2):
        ax.plot([x, x], [y1, y2], color=P["dim"], lw=1.6, zorder=1)

    # 바깥쪽 두 장비
    d.box(1, 51.0, 70, 6.4, P["bg"], ec=P["accent"], lw=2.0)
    badge(3.8, 54.2, 1)
    d.text(6.6, 54.2, "라우터 R1", size=SIZE + 0.5, weight="bold", ha="left")
    d.text(69.4, 54.2, "원격 접속 회선", size=SIZE - 0.5, ha="right")
    line(36, 49.4, 51.0)
    d.box(1, 43.0, 70, 6.4, P["bg"], ec=P["accent"], lw=2.0)
    badge(3.8, 46.2, 2)
    d.text(6.6, 46.2, "방화벽", size=SIZE + 0.5, weight="bold", ha="left")
    d.text(69.4, 46.2, "규칙과 신청서", size=SIZE - 0.5, ha="right")

    for name, net, x, w, nodes in ZONES:
        line(x + w / 2, ZONE_TOP, 43.0)
        d.box(x, ZONE_TOP - ZONE_H, w, ZONE_H, P["chip"])
        d.text(x + 2.0, ZONE_TOP - 3.4, name, size=SIZE + 1, weight="bold", ha="left")
        d.text(x + w - 2.0, ZONE_TOP - 3.4, net, size=SIZE, color=P["accent"], ha="right")
        for i, (node, addr, what, color, order) in enumerate(nodes):
            y = ZONE_TOP - 6.4 - NODE_H - i * STEP
            if order:
                d.box(x + 1.2, y, w - 2.4, NODE_H, P[color], ec=P["accent"], lw=2.0)
                badge(x + 4.0, y + NODE_H / 2, order)
                d.text(x + 6.8, y + 4.4, node, size=SIZE + 0.5, weight="bold", ha="left")
                d.text(x + w - 2.6, y + 4.4, addr, size=SIZE - 0.5, ha="right")
                d.text(x + 6.8, y + 1.8, what, size=SIZE - 0.5, ha="left")
            else:
                d.box(x + 1.2, y, w - 2.4, NODE_H, P["chip"])
                d.text(x + 6.8, y + NODE_H / 2, node, size=SIZE + 0.5, ha="left", color=P["dim"])
                d.text(x + w - 2.6, y + NODE_H / 2, addr, size=SIZE - 0.5, ha="right", color=P["dim"])

    # 점검하는 자리
    d.box(75, ZONE_TOP - 20.4, 24, 20.4, P["chip"])
    line(87, ZONE_TOP, 46.2)
    ax.plot([71.2, 87], [46.2, 46.2], color=P["dim"], lw=1.6, zorder=1)
    d.text(87, ZONE_TOP - 3.4, "사무실", size=SIZE + 1, weight="bold")
    d.text(87, ZONE_TOP - 6.6, "192.168.30.0/24", size=SIZE, color=P["accent"])
    d.box(76.4, 21.0, 21.2, 9.0, P["gray"])
    d.text(87, 27.4, "소라의 PC", size=SIZE + 0.5, weight="bold")
    d.text(87, 23.8, "192.168.30.11", size=SIZE - 0.5)


diagram("97-check-route", draw, w=10.8, h=YMAX * 0.108, ymax=YMAX)
