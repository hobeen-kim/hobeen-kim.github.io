"""10장 3절: kubelet이 런타임에 닿는 길. 1.23까지와 1.24부터 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    rows = ((22.5, "1.23까지\n(도커 엔진을 쓴 노드)"), (2.5, "1.24부터"))
    for y, name in rows:
        d.box(16, y, 82.5, 14.5, P["chip"])
        d.text(8, y + 7.2, name, size=10)
        d.box(65.5, y + 3.2, 14, 8, P["bg"])
        d.text(72.5, y + 7.2, "containerd", size=11)
        d.box(84.5, y + 3.2, 12, 8, P["blue"])
        d.text(90.5, y + 7.2, "컨테이너", size=11)
        d.arrow(79.9, y + 7.2, 84.1, y + 7.2)

    # 예전 길
    y = 22.5
    d.box(18, y + 1.7, 25.5, 11, P["bg"])
    d.text(24, y + 7.2, "kubelet", size=11)
    d.box(30, y + 3.2, 12, 8, P["bg"], ec=P["orange"])
    d.text(36, y + 7.2, "dockershim", size=10)
    d.box(49, y + 3.2, 11, 8, P["bg"], ec=P["orange"])
    d.text(54.5, y + 7.2, "dockerd", size=11)
    d.arrow(42.4, y + 7.2, 48.6, y + 7.2, color=P["orange"])
    d.arrow(60.4, y + 7.2, 65.1, y + 7.2, color=P["orange"])

    d.text(45.8, y + 12.9, "1.24에서 빠진 길", size=9.5, color=P["orange"], ha="left")

    # 지금 길
    y = 2.5
    d.box(18, y + 1.7, 25.5, 11, P["bg"])
    d.text(30.7, y + 7.2, "kubelet", size=11)
    d.arrow(43.9, y + 7.2, 65.1, y + 7.2)
    d.text(54.5, y + 9.6, "CRI", size=11, color=P["accent"])


diagram("10-cri-path", draw, w=12, h=5, ymax=39.5)
