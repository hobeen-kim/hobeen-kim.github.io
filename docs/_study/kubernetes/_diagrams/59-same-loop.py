"""59장 1절: 디플로이먼트 컨트롤러와 보고서 오퍼레이터는 같은 모양으로 돈다 (light/dark PNG)."""
from _common import diagram


def row(d, y, obj, who, made, knows, mine):
    P = d.P
    d.box(2, y, 21, 10, P["gray"])
    d.text(12.5, y + 5, obj, size=10.2)
    d.box(39, y, 24, 10, P["purple"], ec=P["accent"] if mine else None, lw=2.4 if mine else 1.4)
    d.text(51, y + 5, who, size=10.2)
    d.box(79, y, 19, 10, P["blue"])
    d.text(88.5, y + 5, made, size=10.2)
    d.arrow(38.4, y + 7.4, 23.6, y + 7.4, ls="--")
    d.text(31, y + 9.3, "spec을 지켜본다", size=9.2, color=P["dim"])
    d.arrow(38.4, y + 2.6, 23.6, y + 2.6)
    d.text(31, y + 0.6, "status를 적는다", size=9.2, color=P["dim"])
    d.arrow(63.6, y + 7.4, 78.4, y + 7.4)
    d.text(71, y + 9.3, "맞춘다", size=9.2, color=P["dim"])
    d.arrow(78.4, y + 2.6, 63.6, y + 2.6, ls="--")
    d.text(71, y + 0.6, "본다", size=9.2, color=P["dim"])
    d.text(51, y - 2.6, knows, size=9.4, color=P["dim"])


def draw(d):
    row(d, 24, "디플로이먼트\nreplicas: 3", "디플로이먼트 컨트롤러\n(컨트롤러 매니저 안)", "레플리카셋",
        "아는 것: 판을 바꾸는 순서와 파드의 수", False)
    row(d, 5, "FieldReport\n앞들 논, 7일", "보고서 오퍼레이터\n(우리가 띄운 파드)", "잡",
        "아는 것: 보고서를 만드는 법", True)


diagram("59-same-loop", draw, w=11, h=4.4, ymax=38)
