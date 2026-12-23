"""CH61 5절 방화벽을 지나는 동안 출발지와 목적지가 바뀌는 자리 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 47
W, H = 25.0, 9.6
XS = (1.0, 37.5, 74.0)
ROWS = [
    ("손님이 web을 열 때", 27.0, [("198.51.100.77", "203.0.113.10"), ("198.51.100.77", "192.168.10.10"),
                              ("198.51.100.77", "192.168.10.10")], (1, 1), "PRE", "DNAT"),
    ("직원 PC가 바깥에 접속할 때", 4.0, [("192.168.30.25", "198.51.100.80"), ("192.168.30.25", "198.51.100.80"),
                                ("203.0.113.2", "198.51.100.80")], (2, 0), "POST", "SNAT"),
]
HEADS = ("들어올 때", "FORWARD가 보는 것", "나갈 때")


def draw(d):
    P = d.P
    for x, head in zip(XS, HEADS):
        d.text(x + W / 2, 45.0, head, size=SIZE, color=P["dim"])
    for title, y, cells, (col, line), where, nat in ROWS:
        d.text(1.0, y + H + 2.6, title, size=SIZE, weight="bold", ha="left")
        for i, (x, pair) in enumerate(zip(XS, cells)):
            hot = i == col
            d.box(x, y, W, H, P["blue"] if hot else P["chip"], ec=P["accent"] if hot else None, lw=2.4 if hot else 1.2)
            for k, (name, addr) in enumerate(zip(("출발", "목적"), pair)):
                yy = y + (6.7 if k == 0 else 2.9)
                mark = hot and k == line
                color = P["accent"] if mark else P["text"]
                d.text(x + 2.4, yy, name, size=SIZE - 1, color=color, ha="left")
                d.text(x + W - 2.2, yy, addr, size=SIZE, color=color, ha="right", weight="bold" if mark else "normal")
        for i in (0, 1):
            x1, x2 = XS[i] + W, XS[i + 1]
            d.path([(x1 + 0.4, y + H / 2), (x2 - 0.2, y + H / 2)], lw=2.0)
            hook = ("PREROUTING", "POSTROUTING")[i]
            act = nat if hook.startswith(where) else ""
            d.text((x1 + x2) / 2, y + H / 2 + 2.0, hook, size=SIZE - 2.2, color=P["dim"])
            d.text((x1 + x2) / 2, y + H / 2 - 2.2, act, size=SIZE, color=P["accent"], weight="bold")


diagram("61-nat-address", draw, w=11.0, h=YMAX * 0.11, ymax=YMAX)
