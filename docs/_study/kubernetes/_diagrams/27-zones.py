"""27장 4절: 노드만 보고 펴면 한 가용 영역에 몰릴 수 있고, 가용 영역을 보고 펴면 영역마다 남는다 (light/dark PNG)."""
from _common import diagram


def panel(d, x, title, pods, lost):
    P = d.P
    d.text(x + 23, 37, title, size=11.5)
    for z, name in enumerate(("가용 영역 a", "가용 영역 b")):
        zx = x + z * 24
        dead = z == 0
        d.box(zx, 7.5, 22.4, 26.5, P["bg"], ec=P["orange"] if dead else None, lw=2.4 if dead else 1.4)
        d.text(zx + 11.2, 31.2, name + (" (멈춤)" if dead else ""), size=10.5, color=P["orange"] if dead else None)
        for n in range(2):
            nx = zx + 1.2 + n * 10.3
            d.box(nx, 9.5, 9.7, 19, P["chip"])
            d.text(nx + 4.85, 25.6, "노드", size=9.5)
            if pods[z][n]:
                d.box(nx + 0.8, 13, 8.1, 7, P["blue"])
                d.text(nx + 4.85, 16.5, "farm-\napi", size=9.5)
    d.text(x + 23, 3.4, lost, size=10.5, color=P["dim"])


def draw(d):
    panel(d, 1, "노드만 보고 편 배치", ((1, 1), (0, 0)), "남은 파드 0")
    panel(d, 53, "가용 영역까지 보고 편 배치", ((1, 0), (1, 0)), "남은 파드 1")


diagram("27-zones", draw, w=11, h=4.4, ymax=40)
