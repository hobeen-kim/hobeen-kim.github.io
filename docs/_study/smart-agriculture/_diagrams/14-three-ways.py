"""14장 3절: 보정이 트랙터의 수신기까지 오는 세 길."""
from _common import diagram


def draw(d):
    P = d.P
    xs, w, h = (2, 24.5, 47), 16, 7.6
    rows = [
        (36.4, [("나라의 위성기준점\n(백 곳 남짓)", "blue"), ("보정 서버", "purple"), ("휴대전화망", "gray")], "전화가 터지는 곳"),
        (22.4, [("밭 가에 세운\n내 기준국", "blue"), None, ("무전", "gray")], "기준국에서 5~8 km 안"),
        (8.4, [("세계에 흩어진\n관측소", "blue"), ("계산하는 곳", "purple"), ("위성 방송", "gray")], "하늘이 트인 곳"),
    ]
    d.box(82, 8.6, 16, 27.6, P["brown"])
    d.text(90, 22.4, "트랙터의\n수신기", size=13)
    for y, chain, need in rows:
        last = None
        for x, node in zip(xs, chain):
            if node is None:
                continue
            label, color = node
            d.box(x, y - h / 2, w, h, P[color])
            d.text(x + w / 2, y, label, size=11)
            if last is not None:
                d.arrow(last + 0.3, y, x - 0.3, y)
            last = x + w
        d.text(xs[2] + w / 2, y - h / 2 - 2.0, need, size=10, color=P["dim"])
    d.path([(63.4, 38), (77.5, 38), (77.5, 32.4), (81.7, 32.4)])
    d.path([(81.7, 28.2), (71, 28.2), (71, 34.6), (63.4, 34.6)], ls="--")
    d.text(72, 26.2, "내 자리를 올려 보낸다", size=10, color=P["dim"])
    d.arrow(63.3, 22.4, 81.7, 22.4)
    d.path([(63.4, 8.4), (77.5, 8.4), (77.5, 13.6), (81.7, 13.6)])


diagram("14-three-ways", draw, w=11.4, h=5.0, ymax=43)
