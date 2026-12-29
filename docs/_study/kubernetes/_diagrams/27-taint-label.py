"""27장 1절: 테인트는 남을 막고, 톨러레이션은 들어갈 자격만 주고, 라벨과 nodeSelector가 그리로 보낸다 (light/dark PNG)."""
from _common import diagram

ROWS = [("farm-api", "아무것도 적지 않음", True, False),
        ("stats-year", "톨러레이션만", True, True),
        ("stats-year", "톨러레이션과 nodeSelector", False, True)]


def draw(d):
    P = d.P
    d.box(46, 2, 22, 33, P["chip"])
    d.text(57, 38, "saessak-worker\n(표시 없음)", size=10.5)
    d.box(75, 2, 24, 33, P["chip"], ec=P["orange"], lw=2.4)
    d.text(87, 38, "saessak-worker2\n(테인트와 라벨)", size=10.5)
    for i, (name, spec, first, second) in enumerate(ROWS):
        y = 25.5 - i * 10.7
        d.box(1, y, 30, 7.6, P["blue"])
        d.text(16, y + 3.8, f"{name}\n{spec}", size=10)
        mid = y + 3.8
        d.arrow(31.8, mid, 45, mid)
        for x, ok, w in ((57, first, 22), (87, second, 24)):
            if ok:
                d.box(x - 7, y + 0.8, 14, 6, P["blue"], ec=P["accent"], lw=2)
                d.text(x, mid, "갈 수 있다", size=10)
            elif x == 87:
                d.text(x, mid, "테인트에 막힌다", size=10, color=P["orange"])
            else:
                d.text(x, mid, "라벨이 없어 빠진다", size=10, color=P["dim"])


diagram("27-taint-label", draw, w=11, h=4.6, ymax=42)
