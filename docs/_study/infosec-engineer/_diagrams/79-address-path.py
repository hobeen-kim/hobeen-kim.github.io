"""CH79 2절 한 접속이 장비마다 다른 주소로 적히는 길. 이름과 주소는 2장의 전산망과 같다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 45
TOP, NODE_H = 30.0, 8.6
REC, REC_H = 15.4, 8.8
# (왼쪽, 폭, 이름, 주소, 색, 기록에 적히는 주소)
NODES = [
    (1.0, 16.0, "공격자", "198.51.100.23", "brown", None),
    (22.0, 16.0, "라우터", "203.0.113.1", "chip", "198.51.100.23\n→ 203.0.113.10"),
    (43.0, 16.0, "방화벽", "", None, "198.51.100.23\n→ 192.168.10.10\n(203.0.113.10)"),
    (64.0, 15.0, "web", "192.168.10.10", "blue", "온 곳\n198.51.100.23"),
    (84.0, 15.0, "db", "192.168.20.10", "green", "온 곳\n192.168.10.10"),
]


def draw(d):
    P = d.P
    for i, (x, w, name, addr, color, record) in enumerate(NODES):
        cx = x + w / 2
        guard = color is None
        d.box(x, TOP, w, NODE_H, P["bg"] if guard else P[color], ec=P["accent"] if guard else None, lw=2.2 if guard else 1.4)
        if addr:
            d.text(cx, TOP + 5.9, name, size=SIZE + 0.5, weight="bold")
            d.text(cx, TOP + 2.7, addr, size=SIZE)
        else:
            d.text(cx, TOP + NODE_H / 2, name, size=SIZE + 0.5, weight="bold", color=P["accent"])
        if i:
            px, pw = NODES[i - 1][:2]
            d.arrow(px + pw + 0.4, TOP + NODE_H / 2, x - 0.4, TOP + NODE_H / 2, color=P["orange"] if i < 4 else P["accent"])
        if record:
            d.box(x, REC, w, REC_H, P["chip"])
            d.text(cx, REC + REC_H / 2, record, size=SIZE - 0.5)
            d.ax.plot([cx, cx], [TOP - 0.3, REC + REC_H + 0.3], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)
            d.arrow(cx, REC - 0.4, cx, 8.6, color=P["edge"], lw=1.4, ls="--")
    d.text(51, 42.2, "203.0.113.10을 192.168.10.10으로 바꿈", size=SIZE - 0.5, color=P["dim"])
    d.text(81.5, 42.2, "web이 새로 거는 연결", size=SIZE - 0.5, color=P["dim"])
    d.text(9, REC + REC_H / 2, "저마다\n적은 주소", size=SIZE, color=P["dim"])
    d.box(22, 1.6, 77, 6.6, P["blue"])
    d.text(60.5, 4.9, "log 192.168.20.30: 받은 시각을 붙여 모두 보관", size=SIZE + 0.5)


diagram("79-address-path", draw, w=11, h=YMAX * 0.11, ymax=YMAX)
