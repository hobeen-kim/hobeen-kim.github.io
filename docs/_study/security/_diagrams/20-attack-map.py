"""농사 비서의 그림 위에 공격자가 건드릴 수 있는 자리와 볼 장을 얹는다 (light/dark PNG)."""
from importlib import import_module

from _common import diagram

base = import_module("20-assistant-structure")


def draw(d):
    P = d.P
    base.draw(d, steps=False)

    def tag(x, y, w, s):
        d.box(x, y, w, 4.2, P["bg"], ec=P["orange"], lw=1.8)
        d.text(x + w / 2, y + 2.1, s, size=10.2)

    def point(x1, y1, x2, y2):
        d.arrow(x1, y1, x2, y2, color=P["orange"], lw=1.6)

    tag(3.0, 41.4, 22.5, "9~16장 서버의 구멍")
    point(25.9, 43.5, 29.8, 43.5)
    tag(11.5, 11.6, 23.5, "21장 기록에 섞인 지시")
    point(35.4, 13.7, 39.5, 13.7)
    tag(56.8, 11.6, 19.0, "23장 도구의 권한")
    point(56.4, 13.7, 52.5, 13.7)
    tag(63.4, 38.4, 21.5, "22장 밖으로 간 자료")
    point(71, 38.0, 71, 31.8)
    tag(80, 16.6, 18.5, "26장 모델의 출처")
    point(89.2, 21.2, 89.2, 23.2)

    # 이 앱 바깥: 개발자가 날마다 쓰는 AI 도구
    d.box(72, 1.6, 26.5, 5.4, P["blue"])
    d.text(85.2, 4.3, "개발자의 AI 코딩 도구", size=11.2)
    tag(80, 9.6, 18.5, "24장 설정, 25장 실수")
    point(89.2, 9.2, 89.2, 7.4)


diagram("20-attack-map", draw, **base.SIZE)
