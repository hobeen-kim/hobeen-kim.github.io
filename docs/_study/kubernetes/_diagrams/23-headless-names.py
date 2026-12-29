"""23장 3절: 헤드리스 서비스의 이름은 파드 셋의 주소로, 파드의 이름까지 붙이면 그 파드의 주소 하나로 풀린다 (light/dark PNG)."""
from _common import diagram

PODS = [("farm-db-0", 34), ("farm-db-1", 20), ("farm-db-2", 6)]


def draw(d):
    P = d.P
    d.box(2, 29.5, 30, 7.5, P["green"])
    d.text(17, 33.2, "farm-db", size=11)
    d.text(17, 26.6, "셋의 주소를 모두 준다", size=9.5, color=P["dim"])
    d.box(2, 9.5, 30, 7.5, P["green"], ec=P["accent"], lw=2.2)
    d.text(17, 13.2, "farm-db-1.farm-db", size=11)
    d.text(17, 6.6, "하나의 주소만 준다", size=9.5, color=P["dim"])
    for name, y in PODS:
        d.box(66, y - 3.7, 30, 7.5, P["blue"])
        d.text(81, y, name, size=10.5)
        d.arrow(32.6, 33.2, 65.4, y + 1.2, color=P["dim"], lw=1.5)
    d.arrow(32.6, 13.2, 65.4, 18.6, lw=2.4)


diagram("23-headless-names", draw, w=9.5, h=4.1, ymax=41)
