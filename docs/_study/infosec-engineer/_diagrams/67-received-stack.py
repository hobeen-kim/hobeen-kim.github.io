"""CH67 2절 서버를 지날 때마다 Received가 맨 위에 쌓이는 모습 (light/dark PNG)."""
from _common import diagram

LINES = {1: "Received ①", 2: "Received ②", 3: "Received ③"}
SERVERS = [("smtp.customer.example", "10:15:03", 1), ("relay.customer.example", "10:15:05", 2),
           ("mail.saessak.example", "10:15:07", 3)]


def draw(d):
    P = d.P
    w, h, y0 = 24, 5.4, 9.0
    for i, (name, at, n) in enumerate(SERVERS):
        x = 1 + i * 32
        d.box(x, y0 + 24.6, w, 7.2, P["blue"])
        d.text(x + w / 2, y0 + 29.6, name, size=10.5)
        d.text(x + w / 2, y0 + 26.6, at, size=10)
        # 메일: 아래가 처음 쓴 부분, 위로 쌓인다
        d.box(x, y0 - 8.0, w, 7.6, P["green"])
        d.text(x + w / 2, y0 - 4.2, "From, To, Subject\n본문", size=10)
        for k in range(1, n + 1):
            new = k == n
            y = y0 + (k - 1) * (h + 0.7) + 0.4
            d.box(x, y, w, h, P["gray"], ec=P["accent"] if new else None, lw=2.4 if new else 1.2)
            d.text(x + w / 2, y + h / 2, LINES[k], size=11)
        if i < 2:
            d.arrow(x + w + 1, y0 + 4, x + 31, y0 + 4)
    x = 95.4
    d.arrow(x, y0 - 7, x, y0 + 18.6, lw=2.2)
    d.text(x + 0.1, y0 + 21.4, "읽는\n차례", size=10.5, color=P["accent"])


diagram("67-received-stack", draw, w=11, h=4.6, ymax=42)
