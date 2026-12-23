"""CH85 3절 담긴 정보와 기대는 서비스의 가장 높은 값을 따라가는 기밀성, 무결성, 가용성 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 41
W, H = 18.4, 12.4
CELL = ("기밀성", "무결성", "가용성")
# 이름: (왼쪽, 아래, 색, 갈래, 이름, 값, 굵게 두를 칸)
NODES = {
    "member": (1.0, 25.0, "green", "정보", "회원 정보", (3, 2, 2), (0,)),
    "order": (1.0, 5.0, "green", "정보", "주문 정보", (2, 3, 3), (1,)),
    "db": (27.6, 15.0, "blue", "하드웨어", "db 서버", (3, 3, 3), ()),
    "backup": (54.2, 25.0, "green", "정보", "DB 백업본", (3, 3, 2), (0, 1)),
    "doc": (54.2, 5.0, "green", "정보", "사무 문서", (2, 2, 2), ()),
    "file": (80.6, 15.0, "blue", "하드웨어", "file 서버", (3, 3, 2), ()),
}


def draw(d):
    P = d.P
    for x, y, color, kind, name, vals, hot in NODES.values():
        d.box(x, y, W, H, P[color], r=0.02)
        d.text(x + 1.2, y + H - 2.1, name, size=SIZE + 0.5, weight="bold", ha="left")
        d.text(x + W - 1.2, y + H - 2.1, kind, size=SIZE - 1.5, color=P["dim"], ha="right")
        cw = (W - 2.0) / 3
        for i, (label, v) in enumerate(zip(CELL, vals)):
            cx = x + 1.0 + cw * i
            on = i in hot
            d.box(cx + 0.2, y + 1.0, cw - 0.4, 7.0, P["bg"], ec=P["accent"] if on else None, lw=2.2 if on else 1.0, r=0.01)
            d.text(cx + cw / 2, y + 5.9, label, size=SIZE - 2)
            d.text(cx + cw / 2, y + 2.9, str(v), size=SIZE + 2, weight="bold")

    d.arrow(19.8, 29.0, 27.2, 23.6)
    d.arrow(19.8, 13.4, 27.2, 18.8)
    d.arrow(46.4, 23.6, 53.8, 29.0)
    d.arrow(73.0, 29.0, 80.2, 23.6)
    d.arrow(73.0, 13.4, 80.2, 18.8, color=P["dim"])
    # 가용성은 담긴 정보가 아니라 기대는 서비스에서 온다
    d.box(27.6, 2.6, W, 6.4, P["purple"], r=0.02)
    d.text(28.8, 5.8, "주문 사이트", size=SIZE + 0.5, weight="bold", ha="left")
    d.box(39.6, 3.3, 5.2, 5.0, P["bg"], ec=P["accent"], lw=2.2, r=0.01)
    d.text(42.2, 6.9, "가용성", size=SIZE - 2)
    d.text(42.2, 4.8, "3", size=SIZE + 1, weight="bold")
    d.arrow(36.8, 9.2, 36.8, 14.8)
    d.text(38.0, 12.0, "기댄다", size=SIZE - 1, color=P["dim"], ha="left")
    d.text(50.0, 28.9, "베낀다", size=SIZE - 1, color=P["dim"], ha="right")


diagram("85-value-inherit", draw, w=10.4, h=YMAX * 0.108, ymax=YMAX)
