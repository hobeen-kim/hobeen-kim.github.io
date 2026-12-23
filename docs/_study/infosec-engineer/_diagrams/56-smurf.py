"""CH56 2절 스머프: 공격자, 증폭기가 된 남의 망, 피해자 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 42
HOSTS = ["198.51.100.65", "198.51.100.66", "198.51.100.67", "198.51.100.68"]


def draw(d):
    P = d.P
    mid = 19.0
    d.box(1, mid - 4.5, 13, 9, P["brown"])
    d.text(7.5, mid, "공격자", size=SIZE)

    # 증폭기가 된 남의 망
    d.box(43, 1.2, 25, 36.8, P["chip"])
    d.text(55.5, 34.8, "남의 망(증폭기)", size=SIZE + 0.5)
    d.text(55.5, 31.6, "브로드캐스트 198.51.100.127", size=SIZE - 1, color=P["dim"])
    ys = [24.2, 17.4, 10.6, 3.8]
    for name, y in zip(HOSTS, ys):
        d.box(46.5, y, 18, 5, P["gray"])
        d.text(55.5, y + 2.5, name, size=SIZE - 0.5)

    d.box(86, mid - 5.5, 13, 11, P["blue"])
    d.text(92.5, mid, "web\n(피해자)", size=SIZE)

    d.arrow(14.4, mid, 42.6, mid, color=P["orange"], lw=2.0)
    d.text(28.5, mid + 2.2, "에코 요청 하나", size=SIZE)
    d.text(28.5, mid - 2.6, "출발지: web으로 속임", size=SIZE - 0.5, color=P["dim"])
    d.text(28.5, mid - 5.6, "목적지: 브로드캐스트", size=SIZE - 0.5, color=P["dim"])

    for y, target in zip(ys, (4.0, 1.4, -1.4, -4.0)):
        d.arrow(64.9, y + 2.5, 85.6, mid + target, color=P["orange"], lw=1.7)
    d.text(77.5, 33.4, "에코 응답이\n기기마다 하나씩", size=SIZE)


diagram("56-smurf", draw, w=10.4, h=4.4, ymax=YMAX)
