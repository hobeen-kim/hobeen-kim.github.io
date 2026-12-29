"""12장 2절: 구운 이미지는 도커의 창고에만 있고, 노드마다 따로 있는 창고에는 없다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 노트북의 도커: 구운 이미지도, 노드 셋도 이 안에 있다
    d.box(1.5, 1.5, 69.5, 38.5, P["bg"], ec=P["edge"])
    d.text(4, 37.3, "노트북의 도커", size=11, ha="left")

    # 도커의 이미지 창고
    d.box(4.5, 9.5, 21, 17.5, P["brown"])
    d.text(15, 23.9, "도커의 이미지 창고", size=10)
    for y, tag in ((16.4, "1.0"), (11.1, "2.0")):
        d.box(6.2, y, 17.6, 4.3, P["bg"])
        d.text(15, y + 2.1, f"farm-api:{tag}", size=9)

    # 노드 셋. 저마다 창고가 따로 있고, 그 안에 farm-api는 없다
    for name, y in (("saessak-control-plane", 26.2), ("saessak-worker", 14.9), ("saessak-worker2", 3.6)):
        d.box(42.5, y, 26, 9.8, P["chip"])
        d.text(55.5, y + 7.6, name, size=9.5)
        d.box(44.5, y + 1.2, 22, 4.6, P["brown"])
        d.text(55.5, y + 3.4, "이미지 창고 (farm-api 없음)", size=9)
        d.arrow(26, 18.3, 44.1, y + 3.5)
    d.text(33.2, 29.6, "kind load\ndocker-image", size=9.5, color=P["accent"])

    # 도커 허브. 파드가 배정된 saessak-worker가 받으러 간다
    d.box(83.5, 13.5, 15, 9.8, P["gray"])
    d.text(91, 19.9, "도커 허브", size=10.5)
    d.text(91, 16.4, "올린 적 없음", size=9)
    d.arrow(67, 18.4, 83.1, 18.4, color=P["orange"], ls="--")
    d.text(77.3, 22.3, "받으러 갔다가\n거절당함", size=9, color=P["orange"])


diagram("12-image-store", draw, w=11, h=4.6, ymax=41.8)
