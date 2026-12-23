"""CH61 2절 iptables 규칙 한 줄을 테이블, 명령과 체인, 조건, 타깃으로 나눈 그림 (light/dark PNG)."""
from _common import diagram

SIZE = 12
YMAX = 25
PARTS = [
    ("iptables", "", 11, "chip"),
    ("-t filter", "테이블\n(빼면 filter)", 12, "blue"),
    ("-A INPUT", "명령과 체인", 12.5, "blue"),
    ("-s 192.168.30.11", "출발지", 20, "gray"),
    ("-p tcp --dport 22", "프로토콜과 포트", 20, "gray"),
    ("-j ACCEPT", "타깃", 13.5, "blue"),
]


def draw(d):
    P = d.P
    gap = 1.6
    x = (100 - sum(p[2] for p in PARTS) - gap * (len(PARTS) - 1)) / 2
    spans = []
    for code, label, w, color in PARTS:
        d.box(x, 10.4, w, 7.0, P[color], ec=P["accent"] if color == "gray" else None, lw=2.2 if color == "gray" else 1.4)
        d.text(x + w / 2, 13.9, code, size=SIZE)
        d.text(x + w / 2, 5.6, label, size=SIZE - 0.5)
        spans.append((x, x + w))
        x += w + gap
    left, right = spans[3][0], spans[4][1]
    d.ax.plot([left, left, right, right], [18.8, 20.2, 20.2, 18.8], color=P["accent"], lw=1.6)
    d.text((left + right) / 2, 22.6, "조건 (모두 맞아야 한다)", size=SIZE - 0.5, color=P["accent"])


diagram("61-rule-parts", draw, w=11.4, h=YMAX * 0.114, ymax=YMAX)
