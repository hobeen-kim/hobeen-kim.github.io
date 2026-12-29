"""16장 3절: 소식을 받아 사본을 고치고, 이름만 작업 줄에 세우고, 일꾼이 세어 보고 적는다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 3.5, 14.5, 36, P["purple"])
    d.text(8.75, 21.5, "API 서버", size=11)

    d.box(32, 1.5, 66.5, 44, P["chip"])
    d.text(34, 42.4, "레플리카셋 컨트롤러", size=11, ha="left")

    d.box(35, 25.5, 20, 12.5, P["brown"])
    d.text(45, 35, "사본", size=10.5)
    d.text(45, 29.8, "레플리카셋: 적힌 수 3\n파드: 둘", size=9.5)

    # 작업 줄에는 이름만 서 있다
    d.box(67, 25.5, 28.5, 12.5, P["bg"], ec=P["edge"])
    d.text(81.25, 35, "작업 줄", size=10.5)
    for x, name in ((68.5, "farm/farm-web-…"), (82, "farm/farm-api-…")):
        d.box(x, 27.3, 12, 4.8, P["gray"])
        d.text(x + 6, 29.7, name, size=8.5)

    d.box(67, 4.5, 28.5, 9, P["purple"])
    d.text(81.25, 9, "일꾼\n적힌 수와 센 수를 견준다", size=10)

    d.arrow(16.4, 32, 34.6, 32)
    d.text(24, 34.8, "바뀔 때마다\n소식(watch)", size=9.5, color=P["accent"])
    d.arrow(55.4, 32, 66.6, 32)
    d.text(61, 34.2, "이름만", size=9.5, color=P["accent"])
    d.arrow(89.5, 25.1, 89.5, 13.9)
    d.text(93, 19.6, "꺼낸다", size=9.5, color=P["accent"])
    d.arrow(49, 25.1, 66.6, 12.2, color=P["dim"], ls="--", lw=1.5)
    d.text(54, 17.4, "센다", size=9.5, color=P["dim"])
    d.arrow(72.5, 13.9, 72.5, 25.1, color=P["orange"], ls="--")
    d.text(74, 19.6, "안 되면\n쉬었다 다시", size=9.5, color=P["orange"], ha="left")
    d.arrow(66.6, 7, 16.4, 7)
    d.text(41.5, 9, "모자란 파드를 적는다", size=9.5, color=P["accent"])


diagram("16-watch-queue", draw, w=11, h=5.2, ymax=47.3)
