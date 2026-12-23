"""CH56 1절 요청이 지나는 길에서 먼저 차는 곳과 노리는 공격 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 43
LEFT = 14.5
COL_W, GAP = 19.4, 2.0
# (지나는 곳, 색, 바닥나는 것, [노리는 공격], 치솟는 숫자)
COLS = [
    ("회선", "chip", "대역폭", ["UDP 플러딩", "ICMP 플러딩, 스머프"], "bps"),
    ("방화벽", "bg", "연결 표를 뒤지는 힘", ["ACK 플러딩"], "pps"),
    ("서버의 커널", "blue", "연결 대기 줄", ["SYN 플러딩"], "pps"),
    ("웹 프로그램과 DB", "blue", "스레드, DB 연결", ["GET 플러딩", "느린 요청"], "요청 수, 동시 연결 수"),
]
# (갈래 이름, 첫 칸, 끝 칸)
GROUPS = [("대역폭", 0, 0), ("연결을 다루는 자원", 1, 2), ("응용 계층", 3, 3)]


def left(i):
    return LEFT + i * (COL_W + GAP)


def draw(d):
    P, ax = d.P, d.ax
    for name, a, b in GROUPS:
        x0, x1 = left(a), left(b) + COL_W
        d.text((x0 + x1) / 2, 40.6, name, size=SIZE + 0.5, color=P["accent"])
        ax.plot([x0 + 0.4, x1 - 0.4], [38.4, 38.4], color=P["accent"], lw=1.6, zorder=2)

    rows = [("지나는 곳", 32.8), ("바닥나는 것", 24.6), ("노리는 공격", 14.6), ("치솟는 숫자", 4.0)]
    for name, y in rows:
        d.text(1.0, y, name, size=SIZE - 0.5, color=P["dim"], ha="left")

    for i, (place, color, what, attacks, unit) in enumerate(COLS):
        x, cx = left(i), left(i) + COL_W / 2
        d.box(x, 29.6, COL_W, 6.4, P[color], ec=P["accent"] if place == "방화벽" else None,
              lw=2.2 if place == "방화벽" else 1.4)
        d.text(cx, 32.8, place, size=SIZE)
        if i:
            d.arrow(x - GAP - 0.2, 32.8, x + 0.2, 32.8, lw=1.6)
        d.text(cx, 24.6, what, size=SIZE)
        d.arrow(cx, 20.4, cx, 22.8, color=P["orange"], lw=1.6)
        d.box(x, 9.0, COL_W, 11.2, P["brown"])
        for n, name in enumerate(attacks):
            y = 14.6 + (len(attacks) - 1) * 2.3 - n * 4.6
            d.text(cx, y, name, size=SIZE)
        d.text(cx, 4.0, unit, size=SIZE)


diagram("56-where-it-fills", draw, w=11, h=4.75, ymax=YMAX)
