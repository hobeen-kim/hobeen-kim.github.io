"""4장 3절: 알파인의 층 한 벌을 이미지 셋이 함께 쓰고, 컨테이너는 쓰기 계층만 더한다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 1.5, 97, 6.4, P["brown"], ec=P["accent"], lw=2.4)
    d.text(50, 4.7, "알파인의 층 9.31MB (디스크에 한 벌)", size=10.5)

    d.box(1.5, 9.2, 22, 6.4, P["chip"])
    d.text(12.5, 12.4, "alpine:3\n(위에 얹은 것 없음)", size=9.5)

    for x, w, name, mb in ((26.5, 42, "python:3.14-alpine", "49.5MB"), (71.5, 27, "python:3.13-alpine", "다른 파이썬")):
        d.box(x, 9.2, w, 13, P["chip"])
        d.text(x + w / 2, 19.6, name, size=10)
        d.box(x + 2, 11, w - 4, 6, P["brown"])
        d.text(x + w / 2, 14, f"자기 층 셋 ({mb})", size=9.5)

    for x, name, kb in ((26.5, "memo", "20.5kB"), (48.5, "memo2", "4.1kB")):
        d.box(x, 23.5, 20, 7.4, P["blue"])
        d.text(x + 10, 27.2, f"컨테이너 {name}\n쓰기 계층 {kb}", size=9.5)


diagram("04-shared-layers", draw, w=11, h=3.8, ymax=32.4)
