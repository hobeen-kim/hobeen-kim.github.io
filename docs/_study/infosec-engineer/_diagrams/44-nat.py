"""CH44 4절 새싹농장 방화벽의 NAT: 들어오는 길(정적 NAT)과 나가는 길(PAT) (light/dark PNG)."""
from _common import diagram

S = 11
TOP = 48.0


def draw(d):
    P = d.P

    # 구역의 바탕
    d.box(1, 1, 39.5, TOP - 1, P["chip"])
    d.box(59.5, 1, 39.5, TOP - 1, P["chip"])
    d.text(20.7, TOP - 2.6, "바깥", size=S + 1)
    d.text(79.2, TOP - 2.6, "안쪽", size=S + 1)
    d.box(41.8, 1, 16.4, TOP - 1, P["bg"], ec=P["accent"], lw=2.2)
    d.text(50, TOP - 2.6, "방화벽", size=S + 1, color=P["accent"])

    def node(x, y, name, addr, color, w=14.5, h=8.0):
        d.box(x, y, w, h, P[color])
        mid = y + h / 2
        d.text(x + w / 2, mid + 1.5, name, size=S)
        d.text(x + w / 2, mid - 1.5, addr, size=S - 0.5)

    def label(x, y, kind, value, changed):
        d.text(x, y + 5.2, kind, size=S - 0.5, color=P["dim"])
        d.text(x, y + 2.5, value, size=S, color=P["accent"] if changed else None)

    # 들어오는 길
    node(2.2, 32.0, "민지의 집", "198.51.100.77", "gray")
    node(83.3, 32.0, "web", "192.168.10.10", "blue")
    d.arrow(17.2, 34.0, 41.4, 34.0)
    d.arrow(58.6, 34.0, 82.9, 34.0)
    label(29.3, 34.0, "목적지", "203.0.113.10", False)
    label(70.7, 34.0, "목적지", "192.168.10.10", True)
    d.text(50, 38.2, "목적지를\n바꾼다", size=S)
    d.text(50, 33.4, "정적 NAT", size=S, color=P["accent"])

    d.ax.plot([2.4, 97.6], [27.6, 27.6], color=P["edge"], lw=1.0, ls=":", zorder=3)

    # 나가는 길
    node(2.2, 3.4, "바깥 사이트", "198.51.100.80", "blue", h=20.2)
    for y, name, addr, port in ((17.2, "소라의 PC", "192.168.30.11", 40001), (5.6, "옆자리 PC", "192.168.30.12", 40002)):
        node(83.3, y - 2.0, name, addr, "gray")
        d.arrow(82.9, y, 58.6, y)
        d.arrow(41.4, y, 17.2, y)
        label(70.7, y, "출발지", f"{addr}:51344", False)
        label(29.3, y, "출발지", f"203.0.113.2:{port}", True)
    d.text(50, 16.4, "출발지와\n포트를\n바꾼다", size=S)
    d.text(50, 9.8, "PAT", size=S, color=P["accent"])


diagram("44-nat", draw, w=11, h=5.4, ymax=TOP + 1)
