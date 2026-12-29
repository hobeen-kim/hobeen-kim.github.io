"""28장 3절: 축출 API로 온 부탁만 PodDisruptionBudget을 거치고, 나머지는 파드로 바로 간다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 27, 30, 13, P["gray"])
    d.text(17, 33.5, "kubectl drain\n노드를 줄이는 도구\ndescheduler", size=10.5)
    d.arrow(32.4, 33.5, 43.6, 33.5)
    d.text(38, 35.6, "축출 API", size=9.5, color=P["dim"])
    d.box(44, 27, 24, 13, P["purple"], ec=P["accent"], lw=2.4)
    d.text(56, 33.5, "PodDisruptionBudget\n지금 하나 빠져도 되나?", size=10.5)

    d.path([(68.4, 36.5), (90, 36.5), (90, 22.4)])
    d.text(79, 38.4, "예", size=10)
    d.path([(56, 26.8), (56, 22.2), (17, 22.2), (17, 26.6)], color=P["orange"], ls="--")
    d.text(36.5, 24.2, "아니요: 거절(429)", size=9.5, color=P["orange"])

    d.box(80, 9, 18, 13, P["blue"])
    d.text(89, 15.5, "파드", size=11.5)

    d.box(2, 2, 30, 15, P["gray"])
    d.text(17, 9.5, "kubectl delete pod\n롤아웃과 수 줄이기\nkubelet의 축출\nNoExecute 테인트", size=10.5)
    d.arrow(32.4, 12, 79.4, 12)
    d.text(56, 14, "예산을 묻지 않는다", size=9.5, color=P["dim"])


diagram("28-eviction-door", draw, w=11, h=4.7, ymax=42)
