"""CH59 2절 규칙 한 줄의 헤더 일곱 칸과 옵션 (light/dark PNG)."""
from _common import diagram

HEADER = [
    ("alert", "액션", 9.4), ("tcp", "프로토콜", 8.6), ("!192.168.30.0/24", "출발지 주소", 20.4),
    ("any", "출발지 포트", 10.6), ("->", "방향", 7.0), ("192.168.10.10", "목적지 주소", 17.0),
    ("80", "목적지 포트", 10.6),
]
# 조건을 거는 옵션은 blue, 걸린 뒤에 붙일 이름과 번호는 gray
OPTIONS = [
    ('msg:"WEB admin access"', "이름", 27.6, "gray"),
    ("flow:to_server,established", "연결과 방향", 28.4, "blue"),
    ('content:"/admin"; nocase', "보여야 할 글자", 27.0, "blue"),
]
TAIL = [
    ("priority:2", "중요도", 27.6, "gray"), ("sid:1000001", "규칙 번호", 28.4, "gray"),
    ("rev:1", "개정 번호", 27.0, "gray"),
]


def draw(d):
    P = d.P

    def row(items, y, gap):
        x = (100 - sum(i[2] for i in items) - gap * (len(items) - 1)) / 2
        for value, label, w, *color in items:
            d.box(x, y, w, 6.2, P[color[0] if color else "blue"])
            d.text(x + w / 2, y + 3.1, value, size=11.5)
            d.text(x + w / 2, y - 2.0, label, size=10.5, color=P["dim"])
            x += w + gap

    d.text(2.4, 47.4, "헤더: 누가 누구에게", size=11.5, color=P["accent"], ha="left", weight="bold")
    row(HEADER, 38.4, 2.0)
    d.box(1.0, 1.2, 98, 29.6, P["bg"], ec=P["accent"], lw=2.0)
    d.text(2.4, 27.6, "옵션: 무엇이 보여야 하고, 걸리면 뭐라고 부를지", size=11.5, color=P["accent"], ha="left",
           weight="bold")
    row(OPTIONS, 18.0, 3.0)
    row(TAIL, 6.0, 3.0)


diagram("59-rule-parts", draw, w=12, h=5.4, ymax=50)
