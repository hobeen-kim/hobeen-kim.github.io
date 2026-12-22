"""CH3 5절 표적을 먼저 정하는 공격과 문을 먼저 찾는 공격 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    xs, w, h = [18, 46.5, 75], 23.5, 8

    def lane(y, name, steps, at, note):
        d.text(1.5, y + h / 2, name, size=11, ha="left")
        for i, (x, label) in enumerate(zip(xs, steps)):
            d.box(x, y, w, h, P["brown"])
            d.text(x + w / 2, y + h / 2, label, size=10.5)
            if i:
                d.arrow(xs[i - 1] + w + 0.3, y + h / 2, x - 0.3, y + h / 2, color=P["orange"])
        d.box(xs[at], y - 5.6, w, 3.8, P["blue"])
        d.text(xs[at] + w / 2, y - 3.7, note, size=9.6)
        d.arrow(xs[at] + w / 2, y - 1.6, xs[at] + w / 2, y - 0.2, color=P["edge"], lw=1.4)

    lane(25.2, "첩보를 노리면", ["누구를 볼지\n먼저 정한다", "그곳으로 가는 문을\n찾거나 만든다", "들키지 않고\n오래 본다"],
         1, "길목에 있는 작은 회사")
    lane(7.0, "돈을 노리면", ["열리는 문을\n먼저 찾는다", "누구의 문인지\n들여다본다", "팔거나\n돈을 요구한다"],
         0, "문이 열린 작은 회사")


diagram("03-door-or-target", draw, w=10.5, h=3.6, ymax=35)
