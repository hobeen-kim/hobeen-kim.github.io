"""CH79 5절 역추적의 두 갈래 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 54
W, H = 15.0, 6.6
XS = [2.0, 22.4, 42.6, 62.8, 83.0]


def row(d, base, title, nodes, link, back):
    P = d.P
    d.box(0.6, base, 98.8, 25.2, P["chip"])
    d.text(2.4, base + 22.6, title, size=SIZE + 1, weight="bold", ha="left")
    y = base + 11.6
    for x, (name, color) in zip(nodes["xs"], nodes["items"]):
        d.box(x, y, W, H, P[color])
        d.text(x + W / 2, y + H / 2, name, size=SIZE)
    xs = nodes["xs"]
    for a, b in zip(xs, xs[1:]):
        d.arrow(a + W + 0.4, y + H / 2, b - 0.4, y + H / 2, color=P["orange"])
    d.text(50, base + 20.2, link, size=SIZE - 0.5, color=P["dim"])
    left, right, low = xs[0] + W / 2, xs[-1] + W / 2, base + 6.4
    d.path([(right, y - 0.5), (right, low), (left, low)], ls="--", head=False)
    d.arrow(left, low, left, y - 0.3)
    d.text(50, base + 3.4, back, size=SIZE - 0.5, color=P["accent"])


def draw(d):
    row(d, 28.0, "IP 패킷 역추적",
        {"xs": XS, "items": [("공격자", "brown"), ("라우터", "gray"), ("라우터", "gray"), ("라우터", "gray"), ("피해 서버", "blue")]},
        "출발지 주소를 속인 패킷", "라우터가 남긴 표시와 기록을 따라 진짜 출발지를 찾는다")
    row(d, 1.0, "TCP 연결 역추적",
        {"xs": [2.0, 29.0, 56.0, 83.0], "items": [("공격자", "brown"), ("경유 서버", "gray"), ("경유 서버", "gray"), ("피해 서버", "blue")]},
        "서버마다 새로 맺은 연결. 피해 서버에는 마지막 경유 서버의 주소만 남는다",
        "들어온 연결과 나간 연결을 짝지어 첫 자리를 찾는다")


diagram("79-traceback", draw, w=11, h=YMAX * 0.1, ymax=YMAX)
