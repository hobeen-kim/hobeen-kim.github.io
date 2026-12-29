"""43장 3절: 롤바인딩이 그룹과 롤을 잇고, 힘은 그 네임스페이스 안에만 미친다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 네임스페이스 farm
    d.box(25, 13, 73.5, 35, P["chip"])
    d.text(27, 45.4, "네임스페이스 farm", size=11, ha="left")

    d.box(1.5, 25, 17.5, 10, P["gray"])
    d.text(10.25, 30, "개발자 dev\n그룹 farm-developers", size=10)

    d.box(28, 25, 18, 10, P["purple"])
    d.text(37, 30, "롤바인딩\nfarm-developers", size=10.5)

    d.box(55, 25, 18, 10, P["purple"])
    d.text(64, 30, "롤\nfarm-developers", size=10.5)

    d.arrow(27.6, 30, 19.4, 30)
    d.text(22.1, 32.9, "누구에게", size=9.5, color=P["dim"])
    d.arrow(46.4, 30, 54.6, 30)
    d.text(50.5, 32.9, "무엇을", size=9.5, color=P["dim"])

    for y, name, color in ((36.5, "디플로이먼트", "blue"), (26.75, "파드와 로그", "blue"), (17, "시크릿", "brown")):
        d.box(83, y, 13.5, 6.5, P[color])
        d.text(89.75, y + 3.25, name, size=10)
    d.arrow(73.4, 32.5, 82.6, 39.4)
    d.text(74.6, 39.2, "읽기, 만들기,\n고치기", size=9.5, color=P["dim"])
    d.arrow(73.4, 30, 82.6, 30)
    d.text(78.4, 31.9, "읽기", size=9.5, color=P["dim"])
    d.text(73.6, 20.2, "적지 않은 것은 막힌다", size=9.5, color=P["orange"])

    # 다른 네임스페이스
    d.box(25, 1.5, 73.5, 8, P["chip"])
    d.text(27, 5.5, "네임스페이스 kube-system", size=11, ha="left")
    d.text(89, 5.5, "farm의 롤이 닿지 않는다", size=9.5, color=P["orange"], ha="center")


diagram("43-role-binding", draw, w=11, h=5.5, ymax=50)
