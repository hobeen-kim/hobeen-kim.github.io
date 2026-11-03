"""CH8 3절 풀이 크면 DB 안에서 줄을 서고, 풀이 작으면 앱 쪽 풀 앞에서 줄을 선다 (light/dark PNG)."""
from _common import diagram


def cores(d, x0, y, n=4):
    P = d.P
    for i in range(n):
        d.box(x0 + i * 4.6, y, 3.8, 3.4, P["chip"], ec=P["accent"], lw=1.4)
    d.text(x0 + n * 4.6 / 2 - 0.4, y + 5.2, "CPU 코어", size=8.4, color=P["dim"])


def draw(d):
    P = d.P
    ax = d.ax
    # 왼쪽: 큰 풀
    d.text(1, 48, "커넥션 2048개", size=10.8, weight="bold", ha="left", color=P["orange"])
    d.box(2, 8, 10, 32, P["blue"])
    d.text(7, 24, "앱\n스레드", size=9.4)
    for i in range(15):
        y = 9.5 + i * 2.1
        ax.plot([12, 25], [y, 9 + i * 2.15], color=P["orange"], lw=0.9, zorder=2)
    d.text(18.5, 42.5, "커넥션\n2048개", size=8.4, color=P["orange"])
    d.box(25, 4, 22, 38, P["green"])
    d.text(36, 39.3, "DB 서버", size=10, weight="bold")
    cores(d, 27.4, 29)
    for r in range(4):
        for c in range(5):
            d.box(26.6 + c * 4.0, 9.5 + r * 3.7, 3.2, 2.7, P["gray"], lw=0.8)
    d.text(36, 6.3, "코어를 기다리는 세션들", size=8.2, color=P["orange"])
    d.text(24, 1.2, "문맥 전환, 락·캐시 경쟁  →  응답 약 100ms", size=9, color=P["orange"])

    ax.plot([50, 50], [1, 50], color=P["edge"], lw=0.8, zorder=1)

    # 오른쪽: 작은 풀
    d.text(52, 48, "커넥션 96개", size=10.8, weight="bold", ha="left", color=P["accent"])
    d.box(53, 8, 10, 32, P["blue"])
    d.text(58, 24, "앱\n스레드", size=9.4)
    d.box(65, 12, 9, 24, P["purple"])
    d.text(69.5, 33.3, "풀 앞\n대기", size=8.6)
    for i in range(5):
        d.box(66.2, 13.5 + i * 3.4, 6.6, 2.4, P["chip"], lw=0.8)
    d.arrow(63, 24, 65, 24, color=P["dim"], lw=1.2)
    for i in range(4):
        d.arrow(74, 17 + i * 4.5, 77, 17 + i * 4.5, color=P["accent"], lw=1.4)
    d.text(75.5, 37.6, "커넥션\n96개", size=8.4, color=P["accent"])
    d.box(77, 4, 22, 38, P["green"])
    d.text(88, 39.3, "DB 서버", size=10, weight="bold")
    cores(d, 79.4, 29)
    for c in range(4):
        d.box(79.4 + c * 4.6, 18, 3.8, 3.4, P["gray"], lw=0.8)
    d.text(88, 14.5, "곧바로 실행", size=8.2, color=P["accent"])
    d.text(76, 1.2, "대기는 앱 쪽에서 싸게  →  응답 약 2ms", size=9, color=P["accent"])


diagram("08-pool-size-queue", draw, w=13, h=6.5, xmax=100, ymax=50)
