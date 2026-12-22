"""빼앗긴 역할을 끊는 두 순서: 뒤집으면 그 사이에 빌려 간 자격 증명이 남는다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    h = 5.6
    x1, x2, w = 21, 53, 19

    def row(y, name, first, second, gap, left, bad):
        d.text(1.5, y + h / 2, name, size=10.8, ha="left", weight="bold")
        for x, label in ((x1, first), (x2, second)):
            d.box(x, y, w, h, P["bg"], ec=P["accent"], lw=1.8)
            d.text(x + w / 2, y + h / 2, label, size=10.2)
        d.arrow(x1 + w + 0.4, y + h / 2, x2 - 0.4, y + h / 2, color=P["orange"] if bad else P["accent"])
        d.text((x1 + w + x2) / 2, y + h / 2 + 2.0, gap, size=9.4, color=P["dim"])
        d.arrow(x2 + w + 0.4, y + h / 2, 78.6, y + h / 2, color=P["orange"] if bad else P["accent"])
        d.box(79, y, 19.5, h, P["brown" if bad else "green"], ec=P["orange"] if bad else P["accent"], lw=1.8)
        d.text(88.7, y + h / 2, left, size=10.2)

    row(9.8, "바른 순서", "새로 빌리는 길을\n막는다", "나간 것을\n모두 끊는다", "빌리지 못한다", "남은 것이 없다", False)
    row(1.2, "뒤집힌 순서", "나간 것을\n모두 끊는다", "새로 빌리는 길을\n막는다", "또 빌려 간다", "사이에 나간 것이\n그대로 통한다", True)


diagram("28-revoke-order", draw, w=11, h=2.0, ymax=17.4)
