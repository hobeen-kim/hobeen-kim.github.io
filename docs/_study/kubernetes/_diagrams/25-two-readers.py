"""25장 1절: 요청은 스케줄러가, 한도는 노드의 커널이 본다. CPU 요청은 두 곳에서 쓰인다 (light/dark PNG)."""
from _common import diagram

W, H = 25, 6.2
LEFT = [
    (37, "메모리 요청 64Mi"),
    (28, "CPU 요청 50m"),
    (14.5, "CPU 한도 (안 적음)"),
    (5.5, "메모리 한도 128Mi"),
]
FILES = [(20.8, "cpu.weight", "11"), (12.7, "cpu.max", "max 100000"), (4.6, "memory.max", "134217728")]


def draw(d):
    P = d.P
    d.box(1.5, 2.5, 31, 44.5, P["bg"], ec=P["edge"])
    d.text(17, 44.7, "farm-api.yaml", size=11)
    for y, label in LEFT:
        d.box(4.5, y, W, H, P["blue"])
        d.text(4.5 + W / 2, y + H / 2, label, size=11)

    d.box(58, 35.5, 40.5, 11.5, P["purple"])
    d.text(78.25, 41.2, "스케줄러\n요청의 합이 노드에 들어가나", size=11)

    d.box(58, 2.5, 40.5, 30, P["chip"])
    d.text(78.25, 30, "노드의 커널", size=11)
    for y, name, value in FILES:
        d.box(62, y, 33, H, P["bg"])
        d.text(64, y + H / 2, name, size=10.5, ha="left")
        d.text(93, y + H / 2, value, size=10.5, ha="right")

    x0 = 4.5 + W + 0.8
    d.arrow(x0, 40.1, 57.2, 42.6)
    d.arrow(x0, 32, 57.2, 38.4)
    d.arrow(x0, 30.2, 61.2, 24.4)
    d.arrow(x0, 17.4, 61.2, 16)
    d.arrow(x0, 8.4, 61.2, 7.8)


diagram("25-two-readers", draw, w=10, h=4.7, ymax=48.5)
