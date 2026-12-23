"""CH78 1절 전자화폐가 도는 세 단계: 인출, 지불, 예치 (light/dark PNG)."""
from _common import diagram

SIZE = 12
YMAX = 39
W, H = 22, 8.4


def draw(d):
    P = d.P
    d.box(39, 28.6, W, H, P["green"])
    d.text(50, 32.8, "은행", size=SIZE + 0.5, weight="bold")
    d.box(5, 3.0, W, H, P["gray"])
    d.text(16, 7.2, "민지", size=SIZE + 0.5, weight="bold")
    d.box(73, 3.0, W, H, P["blue"])
    d.text(84, 7.2, "새싹농장", size=SIZE + 0.5, weight="bold")

    d.path([(38.4, 32.8), (16, 32.8), (16, 12.0)])
    d.text(13.8, 22.4, "1. 인출", size=SIZE, ha="right", weight="bold")
    d.text(18.2, 22.4, "예금을 전자화폐로\n바꿔 받는다", size=SIZE - 1, ha="left", color=P["dim"])

    d.arrow(27.8, 7.2, 72.4, 7.2)
    d.text(50, 10.4, "2. 지불", size=SIZE, weight="bold")
    d.text(50, 4.0, "전자화폐를 건넨다", size=SIZE - 1, color=P["dim"])

    d.path([(84, 12.0), (84, 32.8), (61.8, 32.8)])
    d.text(86.2, 22.4, "3. 예치", size=SIZE, ha="left", weight="bold")
    d.text(81.8, 22.4, "받은 것을 은행에\n넣고 예금으로 바꾼다", size=SIZE - 1, ha="right", color=P["dim"])


diagram("78-ecash-cycle", draw, w=9.6, h=YMAX * 0.1, ymax=YMAX)
