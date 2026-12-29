"""CH55 5절 새 이미지가 클러스터까지 가는 길 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 14, 16, 10, P["gray"])
    d.text(10, 20.4, "앱 저장소", size=11)
    d.text(10, 16.9, "farm-api의 코드", size=9.3, color=P["dim"])
    d.box(27, 14, 12, 10, P["gray"])
    d.text(33, 19, "CI", size=11.5)
    d.box(48, 26, 18, 9, P["brown"])
    d.text(57, 32, "레지스트리", size=11)
    d.text(57, 28.5, "farm-api:2.1", size=9.5, color=P["dim"])
    d.box(48, 3, 18, 10, P["gray"], ec=P["accent"], lw=2)
    d.text(57, 9.6, "deploy 저장소", size=11)
    d.text(57, 5.8, "overlays/prod", size=9.5, color=P["dim"])
    d.box(76, 1, 22, 36, P["chip"])
    d.text(87, 34.3, "클러스터", size=10, color=P["dim"])
    d.box(79, 24, 16, 7.5, P["blue"])
    d.text(87, 27.8, "farm-api 파드", size=10.5)
    d.box(79, 4.2, 16, 7.5, P["green"])
    d.text(87, 8, "Argo CD", size=11)

    d.arrow(18.6, 19, 26.4, 19)
    d.arrow(39.5, 22, 47.4, 29.5)
    d.text(41, 28.3, "이미지", size=9.5, color=P["dim"])
    d.arrow(39.5, 16, 47.4, 9.5)
    d.text(39.3, 9.7, "변경 요청", size=9.5, color=P["dim"])
    d.arrow(78.4, 8, 66.8, 8)
    d.text(71.2, 10.2, "읽어 온다", size=9.3, color=P["dim"])
    d.arrow(87, 12.3, 87, 23.4)
    d.text(91, 17.8, "맞춘다", size=9.5, color=P["dim"])
    d.arrow(78.4, 29, 66.8, 30.5, ls="--")
    d.text(71.2, 32.4, "받는다", size=9.3, color=P["dim"])


diagram("55-flow", draw, w=11, h=4.6, ymax=38)
