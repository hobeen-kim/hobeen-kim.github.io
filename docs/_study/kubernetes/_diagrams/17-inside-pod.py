"""17장 2절: 파드 안의 세 컨테이너는 주소와 호스트 이름을 함께 쓰고, 파일은 함께 붙인 폴더로 주고받는다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(19.5, 1.5, 79, 43.5, P["blue"])
    d.text(22, 42.2, "파드 farm-web", size=11, ha="left")

    d.box(22, 14, 74, 25, P["chip"], ec=P["accent"], lw=2.2)
    d.text(24, 36.3, "함께 쓴다: 주소 10.244.1.77, 호스트 이름 farm-web", size=10, ha="left")
    for x, w, label in ((24.5, 20, "web\nnginx가 80번을 연다"), (53, 20, "notice\n알림을 적는 도우미"),
                        (77.5, 16.5, "pause\n주소를 붙잡고\n잠만 잔다")):
        d.box(x, 17, w, 15.5, P["bg"])
        d.text(x + w / 2, 24.8, label, size=10)

    d.arrow(52.6, 27, 44.9, 27)
    d.text(48.8, 29.4, "localhost", size=9, color=P["accent"])

    d.box(36, 3.5, 25, 6.5, P["brown"])
    d.text(48.5, 6.8, "함께 붙인 폴더 pages", size=10)
    d.arrow(63, 16.6, 56, 10.4)
    d.text(66.5, 11.8, "5초마다 쓴다", size=9.5)
    d.arrow(41, 10.4, 34.5, 16.6)
    d.text(31.8, 11.8, "읽는다", size=9.5)

    d.box(1.5, 20.3, 12.5, 9, P["gray"])
    d.text(7.75, 24.8, "요청\n10.244.1.77", size=9.5)
    d.arrow(14.4, 24.8, 24.1, 24.8)


diagram("17-inside-pod", draw, w=11, h=5.1, ymax=46.4)
