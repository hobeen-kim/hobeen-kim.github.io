"""부록 Spring Boot 1절: 한 글자를 고쳤을 때 jar 통째와 층으로 나눈 이미지가 다시 보내는 것 (light/dark PNG)."""
from _common import diagram


def stack(d, x, title, rows, foot):
    P = d.P
    w = 42
    d.text(x + w / 2, 43.5, title, size=11.5)
    y = 5.5
    for h, label, color, hot in rows:
        d.box(x, y, w, h, P[color], ec=P["orange"] if hot else None, lw=2.4 if hot else 1.4)
        d.text(x + w / 2, y + h / 2, label, size=10.5)
        y += h + 1.2
    d.text(x + w / 2, 2.4, foot, size=10.5, color=P["orange"])


def draw(d):
    base = (11, "바탕 이미지 (JRE)\n115MB", "gray", False)
    stack(d, 4, "jar를 통째로", [
        base,
        (22.4, "app.jar\n라이브러리와 우리 코드\n20.3MB", "blue", True),
    ], "다시 보내는 것 20.3MB")
    stack(d, 54, "층으로 나눠서", [
        base,
        (14.2, "dependencies\n라이브러리 20.0MB", "brown", False),
        (7, "application\n우리 코드 3KB", "blue", True),
    ], "다시 보내는 것 3KB")


diagram("appendix-spring-boot-layers", draw, w=10, h=4.6, ymax=46)
