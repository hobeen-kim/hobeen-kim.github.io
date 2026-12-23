"""CH25 1절 바이러스, 웜, 트로이 목마가 옮겨 가는 방법을 한 줄씩 견준 그림 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 45.6
LANE = 15.2
XS = [18, 47, 76]
W, H = 21, 8.6


def draw(d):
    P = d.P

    def lane(i, name, steps, nodes):
        y = YMAX - 3.4 - H - i * LANE
        d.text(8, y + H / 2, name, size=SIZE + 0.5, weight="bold")
        for x, node in zip(XS, nodes):
            node(x, y)
        for k, (label, hot) in enumerate(steps):
            x1, x2 = XS[k] + W, XS[k + 1]
            d.arrow(x1 + 0.4, y + H / 2, x2 - 0.4, y + H / 2, color=P["orange"])
            d.text((x1 + x2) / 2, y + H / 2 + 2.6, label, size=SIZE - 1,
                   color=P["orange"] if hot else P["dim"])

    def infected(name):
        def node(x, y):
            d.box(x, y, W, H, P["gray"])
            d.box(x + 13.6, y + 1.2, 6.4, H - 2.4, P["brown"])
            d.text(x + 6.9, y + H / 2, name, size=SIZE)
            d.text(x + 16.8, y + H / 2, "조각", size=SIZE - 0.5)
        return node

    def worm(name):
        def node(x, y):
            d.box(x, y, W, H, P["gray"])
            d.box(x + 11.4, y + 1.2, 8.4, H - 2.4, P["brown"])
            d.text(x + 5.6, y + H / 2, name, size=SIZE)
            d.text(x + 15.6, y + H / 2, "웜", size=SIZE)
        return node

    def trojan(x, y):
        d.box(x, y, W, H, P["brown"])
        d.text(x + W / 2, y + H / 2, "송장 프로그램\n(속에 악성코드)", size=SIZE - 0.5)

    def pc(x, y):
        d.box(x, y, W, H, P["gray"])
        d.text(x + W / 2, y + H / 2, "직원의 PC", size=SIZE)

    def stop(x, y):
        d.text(x + W / 2, y + H / 2, "더 옮겨 가지 않는다", size=SIZE, color=P["dim"])

    lane(0, "바이러스", [("사람이 켠다", False)] * 2,
         [infected("라벨\n프로그램"), infected("급여\n프로그램"), infected("재고\n프로그램")])
    lane(1, "웜", [("저절로", True)] * 2, [worm("PC 1"), worm("PC 2"), worm("PC 3")])
    lane(2, "트로이\n목마", [("사람이\n설치한다", False)], [trojan, pc, stop])
    for i in (0, 1):
        y = YMAX - 3.4 - H - i * LANE - (LANE - H) / 2
        d.ax.plot([1, 99], [y, y], color=P["edge"], lw=0.8, ls=":")


diagram("25-spread", draw, w=10.2, h=4.65, ymax=YMAX)
