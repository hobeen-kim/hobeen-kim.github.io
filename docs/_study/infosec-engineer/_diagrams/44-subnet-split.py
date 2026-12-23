"""CH44 2절 /24 하나를 /26 넷으로 나누기: 빌린 2비트와 네 서브넷, 150의 자리 (light/dark PNG)."""
from _common import diagram

ADDR = 150
BORROW = 2


def draw(d):
    P = d.P
    bits = f"{ADDR:08b}"

    # 위: 주소의 비트
    d.text(18.5, 41.6, "네트워크 부분 24비트", size=11.5)
    d.box(2, 31, 33, 7.4, P["blue"])
    d.text(18.5, 34.7, "192.168.30", size=14)
    cell, x0 = 6.4, 38.5
    for i, b in enumerate(bits):
        lent = i < BORROW
        x = x0 + i * cell + (0 if lent else 2.2)
        d.box(x, 31, cell - 0.5, 7.4, P["blue"] if lent else P["gray"],
              ec=P["accent"] if lent else None, lw=2.4 if lent else 1.4)
        d.text(x + (cell - 0.5) / 2, 34.7, b, size=15)
    d.text(x0 + cell, 41.6, "빌린 2비트", size=11.5, color=P["accent"])
    d.text(x0 + 2.2 + cell * 5, 41.6, "호스트 부분 6비트", size=11.5)
    d.text(95.6, 34.7, f"= {ADDR}", size=14)

    # 아래: 네 서브넷
    w, gap = 23.4, 0.9
    size = 256 >> BORROW
    for k in range(1 << BORROW):
        x = 2 + k * (w + gap)
        start, end = k * size, (k + 1) * size - 1
        hit = start <= ADDR <= end
        d.box(x, 8, w, 13.6, P["blue"] if hit else P["chip"],
              ec=P["accent"] if hit else None, lw=2.4 if hit else 1.4)
        d.text(x + w / 2, 18.7, f"{k:02b}", size=13, color=P["accent"])
        d.text(x + w / 2, 14.6, f"192.168.30.{start}/26", size=11.5)
        d.text(x + w / 2, 10.8, f".{start} ~ .{end}", size=11.5)
        if hit:
            mx = x + w * (ADDR - start) / size
            d.arrow(mx, 2.6, mx, 7.6, lw=1.8)
            d.text(mx + 1.4, 3.4, f".{ADDR}", size=12, ha="left")
            d.path([(x0 + cell - 0.2, 30.6), (x0 + cell - 0.2, 26.4), (x + w / 2, 26.4), (x + w / 2, 22.0)], lw=1.8)


diagram("44-subnet-split", draw, w=10.5, h=4.6, ymax=44)
