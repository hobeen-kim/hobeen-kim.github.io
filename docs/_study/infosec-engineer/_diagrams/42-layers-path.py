"""CH42 2절 민지의 요청이 층을 내려가 라우터와 스위치를 지나 web에서 다시 올라가는 길 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11, 57.5
BASE, H = 7.4, 6.2
LAYERS = ["1 물리", "2 데이터 링크", "3 네트워크", "4 전송", "5 세션", "6 표현", "7 응용"]
# (이름, 왼쪽, 폭, 층 수, 색). 사이는 모두 10.5다
STACKS = [("민지의 휴대폰", 1.3, 19, 7, "gray"), ("라우터", 30.8, 14, 3, "bg"),
          ("스위치", 55.3, 14, 2, "bg"), ("web", 79.8, 19, 7, "blue")]
SIDE, OVER = 2.8, 2.0


def draw(d):
    P = d.P
    for name, x, w, n, color in STACKS:
        for i in range(n):
            d.box(x, BASE + i * H, w, H - 0.5, P[color])
            d.text(x + w / 2, BASE + i * H + (H - 0.5) / 2, LAYERS[i], size=11.5)
        d.text(x + w / 2, BASE + n * H + (3.0 if n == 7 else 5.0), name, size=12.5, weight="bold")

    low, top = BASE - 3.2, BASE + 6.5 * H
    phone, router, switch, web = [(x, x + w, BASE + n * H + OVER - 0.5) for _, x, w, n, _ in STACKS]
    points = [(phone[1] + SIDE, top), (phone[1] + SIDE, low)]
    for left, right, hill in (router, switch):
        points += [(left - SIDE, low), (left - SIDE, hill), (right + SIDE, hill), (right + SIDE, low)]
    points += [(web[0] - SIDE, low), (web[0] - SIDE, top)]
    d.path(points, lw=2.4)
    for a, b, label in ((phone[1], router[0], "전파, 케이블"), (router[1], switch[0], "케이블"), (switch[1], web[0], "케이블")):
        d.text((a + b) / 2, low - 2.0, label, size=10, color=P["dim"])


diagram("42-layers-path", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
