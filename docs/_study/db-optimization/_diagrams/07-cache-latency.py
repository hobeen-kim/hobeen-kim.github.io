"""CH7 1절 책상, 책장, 창고 비유: 저장 장치까지의 거리와 대략의 지연 시간 (light/dark PNG)."""
from _common import diagram

ROWS = [
    # (y, 도착 x, 이름, 예, 시간, 배수, 색)
    (31, 30, "책상 위: 메모리(RAM)", "Redis, DB 버퍼 풀", "약 100ns", "", "green"),
    (19, 50, "책장: SSD", "DB 데이터 파일", "약 0.1ms", "메모리의 약 1,000배", "brown"),
    (7, 70, "창고: HDD", "DB 데이터 파일(옛 서버)", "약 10ms", "메모리의 약 100,000배", "gray"),
]


def draw(d):
    P = d.P
    d.box(2, 3, 14, 34, P["blue"])
    d.text(9, 23, "CPU", size=12, weight="bold")
    d.text(9, 18.5, "책을 읽는\n사람", size=9, color=P["dim"])

    for y, x_end, name, ex, t, mul, fc in ROWS:
        d.arrow(16.5, y, x_end, y, color=P["accent"], lw=2.0)
        d.text((16.5 + x_end) / 2, y + 1.9, t, size=9.5, weight="bold", color=P["accent"])
        if mul:
            d.text((16.5 + x_end) / 2, y - 1.9, mul, size=8.4, color=P["dim"])
        d.box(x_end + 0.5, y - 4.2, 27, 8.4, P[fc])
        d.text(x_end + 14, y + 1.3, name, size=10, weight="bold")
        d.text(x_end + 14, y - 1.9, ex, size=8.4, color=P["dim"])


diagram("07-cache-latency", draw, w=12, h=4.8, xmax=100, ymax=40)
