"""26장 5절: 막아 둔 노드를 풀어도 파드는 옮겨 가지 않고, 다시 띄워야 나뉜다 (light/dark PNG)."""
from _common import diagram

PANELS = [("한 노드를 막고 띄운 때", 3, 0, True), ("막은 것을 푼 뒤", 3, 0, False), ("모두 다시 띄운 뒤", 1, 2, False)]


def draw(d):
    P = d.P
    for i, (title, a, b, shut) in enumerate(PANELS):
        x = 1 + i * 34.5
        d.text(x + 14.5, 37.5, title, size=11)
        for j, (name, n) in enumerate((("worker", a), ("worker2", b))):
            nx = x + j * 15
            closed = shut and j == 1
            d.box(nx, 3, 14, 31, P["chip"], ec=P["orange"] if closed else None, lw=2.4 if closed else 1.4)
            d.text(nx + 7, 31, name, size=10)
            for k in range(n):
                d.box(nx + 1.6, 20.5 - k * 7.8, 10.8, 6, P["blue"], ec=P["accent"] if i == 2 else None, lw=2.2 if i == 2 else 1.4)
                d.text(nx + 7, 23.5 - k * 7.8, "farm-api", size=9.5)
            if closed:
                d.text(nx + 7, 16, "막아 둠", size=10, color=P["orange"])
            elif n == 0:
                d.text(nx + 7, 16, "비어 있다", size=10, color=P["dim"])
        if i < 2:
            d.arrow(x + 29.7, 18.5, x + 33.9, 18.5)


diagram("26-stay", draw, w=11, h=4.4, ymax=40)
