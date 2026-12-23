"""CH49 1절 장비마다 패킷을 어디까지 읽고 보낼 곳을 정하는가 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

SIZE = 10.5
LEFT = 23.0
# (이름, 정하는 데 쓰는 값, 폭)
PARTS = [("이더넷 헤더", "MAC 주소", 18), ("IP 헤더", "IP 주소", 17), ("TCP 헤더", "포트", 15), ("HTTP 요청", "URL, 헤더, 쿠키", 25)]
DEVICES = [("L2 스위치", 1), ("라우터, L3 스위치", 2), ("L4 스위치", 3), ("L7 스위치", 4)]


def draw(d):
    P = d.P
    x, edges = LEFT, [LEFT]
    for name, key, w in PARTS:
        d.ax.add_patch(Rectangle((x, 25.4), w, 8.2, facecolor=P["blue"], edgecolor=P["edge"], lw=1.4, zorder=3))
        d.text(x + w / 2, 31.2, name, size=SIZE)
        d.text(x + w / 2, 27.8, key, size=SIZE - 0.5, color=P["accent"])
        x += w
        edges.append(x)
    d.text(LEFT - 2, 29.5, "패킷", size=SIZE, color=P["dim"], ha="right")
    for i, (name, depth) in enumerate(DEVICES):
        y = 19.4 - i * 5.6
        d.text(LEFT - 2, y + 1.6, name, size=SIZE, ha="right")
        d.box(LEFT + 0.3, y, edges[depth] - LEFT - 0.6, 3.2, P["purple"] if depth > 2 else P["green"])
    for e in edges[1:-1]:
        d.ax.plot([e, e], [1.6, 25.2], color=P["edge"], lw=0.9, ls=":", zorder=1)


diagram("49-read-depth", draw, w=10, h=3.5, ymax=35)
