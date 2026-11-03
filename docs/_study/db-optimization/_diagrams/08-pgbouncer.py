"""CH8 7절 PgBouncer가 많은 앱 커넥션을 적은 DB 커넥션으로 묶는 구조 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    ax = d.ax
    for i, off in enumerate((2.0, 1.0, 0.0)):
        d.box(2 + off, 6 + off, 20, 26, P["blue"], lw=1.1)
    d.text(12, 22, "앱 인스턴스 1~100", size=10, weight="bold")
    d.text(12, 17.5, "커넥션 1000개", size=9, color=P["dim"])

    for i in range(14):
        ax.plot([22.5, 40], [7.5 + i * 1.8, 13 + i * 1.1], color=P["accent"], lw=0.9, zorder=2)
    d.text(31, 33.5, "클라이언트 커넥션", size=8.6, color=P["dim"])

    d.box(40, 9, 21, 22, P["purple"])
    d.text(50.5, 24.5, "PgBouncer", size=11, weight="bold")
    d.text(50.5, 20, "Transaction Mode", size=9)
    d.text(50.5, 15, "max_client_conn = 1000", size=8.2, color=P["dim"])

    for i in range(4):
        d.arrow(61, 14 + i * 4, 76, 14 + i * 4, color=P["accent"], lw=1.6)
    d.text(68.5, 33.5, "서버 커넥션", size=8.6, color=P["dim"])

    d.box(76, 9, 22, 22, P["green"])
    d.text(87, 24.5, "PostgreSQL", size=11, weight="bold")
    d.text(87, 20, "커넥션 20개", size=9)
    d.text(87, 15, "default_pool_size = 20", size=8.2, color=P["dim"])


diagram("08-pgbouncer", draw, w=12, h=4.56, xmax=100, ymax=38)
