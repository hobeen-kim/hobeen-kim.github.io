"""CH26 2절 요청이 스레드와 연결 풀을 거쳐 DB에 닿는 길 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    for i in range(3):
        y = 30.5 - i * 14
        d.box(13, y, 55, 12, P["purple"])
        d.text(15, y + 9.6, f"Keycloak {i + 1}", size=9.8, ha="left")
        d.box(16, y + 1.6, 20, 5.8, P["bg"])
        d.text(26, y + 4.5, "작업 스레드 50개", size=9.8)
        d.box(46, y + 1.6, 19, 5.8, P["chip"])
        d.text(55.5, y + 4.5, "연결 풀 30개", size=9.8)
        d.arrow(36.4, y + 4.5, 45.6, y + 4.5, lw=1.5)
        d.arrow(4.5, y + 4.5, 15.6, y + 4.5, color=P["edge"], lw=1.4)
        d.arrow(65.4, y + 4.5, 79.6, 22.5 + (1 - i) * 3.2, lw=1.5)
    d.text(41, 38.6, "DB가 필요할 때만", size=8.8, color=P["dim"])
    d.text(8.5, 37.6, "요청", size=10)
    d.box(80, 13.5, 17.5, 18, P["chip"], ec=P["accent"], lw=2.0)
    d.text(88.7, 25.6, "PostgreSQL", size=11)
    d.text(88.7, 19.2, "받을 수 있는\n연결 100개", size=9.8, color=P["dim"])
    d.text(76, 38, "30 × 3 = 90", size=10)


diagram("26-connections", draw, w=10.5, h=4.5, ymax=45)
