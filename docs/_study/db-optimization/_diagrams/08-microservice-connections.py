"""CH8 6절 마이크로서비스 커넥션 합계와 PostgreSQL 기본 max_connections 비교 (light/dark PNG)."""
from _common import diagram

SERVICES = [
    ("서비스 A", 10, 38, "10대 × 풀 10 = 100"),
    ("서비스 B", 5, 27, "5대 × 풀 10 = 50"),
    ("서비스 C", 20, 13, "20대 × 풀 10 = 200"),
]


def draw(d):
    P = d.P
    for name, n, y, calc in SERVICES:
        d.text(1, y + 1.2, name, size=9.8, weight="bold", ha="left")
        d.text(1, y - 2.2, calc, size=8.4, ha="left", color=P["dim"])
        for i in range(n):
            row, col = divmod(i, 10)
            d.box(21 + col * 2.9, y + 1.0 - row * 3.6, 2.3, 2.8, P["blue"], lw=0.8)
        d.arrow(50.5, y, 62, 25, color=P["accent"], lw=1.6)

    d.box(62, 8, 37, 34, P["green"])
    d.text(80.5, 38.5, "PostgreSQL", size=10.8, weight="bold")
    d.text(80.5, 35, "max_connections 100 (기본값)", size=8.6, color=P["dim"])
    x0, w = 65, 31
    cap = w * 100 / 350
    d.box(x0, 22, cap, 6, P["chip"], ec=P["accent"], lw=1.6)
    d.text(x0 + cap / 2, 25, "100", size=9.2, color=P["accent"], weight="bold")
    d.box(x0 + cap, 22, w - cap, 6, P["chip"], ec=P["orange"], lw=1.6)
    d.text(x0 + cap + (w - cap) / 2, 25, "250개는 접속 거부", size=8.8, color=P["orange"])
    d.text(80.5, 30.8, "들어오려는 커넥션 350개", size=9.2, weight="bold", color=P["orange"])
    d.text(80.5, 16.5, "넘는 연결은 FATAL 에러로 거절", size=8.6, color=P["orange"])


diagram("08-microservice-connections", draw, w=12, h=5.28, xmax=100, ymax=44)
