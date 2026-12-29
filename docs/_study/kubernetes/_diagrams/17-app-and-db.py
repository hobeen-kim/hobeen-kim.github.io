"""17장 3절: DB까지 한 파드에 넣고 늘리면 기록이 둘로 갈리고, 파드를 나누면 기록은 한 곳에 남는다 (light/dark PNG)."""
from _common import diagram


def pod(d, x, y, w, h, title):
    d.box(x, y, w, h, d.P["blue"])
    d.text(x + w / 2, y + h - 2.6, title, size=9.5)


def part(d, x, y, w, label, color="bg", h=5.8):
    d.box(x, y, w, h, d.P[color])
    d.text(x + w / 2, y + h / 2, label, size=9.5)


def draw(d):
    P = d.P
    d.text(24.5, 42.3, "한 파드에 넣고 둘로 늘리면", size=11.5)
    d.box(14, 32.5, 21, 6, P["green"])
    d.text(24.5, 35.5, "서비스 farm-api", size=10)
    for x, name, rows, color in ((1.5, "파드 …-vbsk8", "db: 기록 2건", "brown"), (26.5, "파드 …-ttm2v", "db: 비어 있음", "bg")):
        pod(d, x, 1.5, 21, 23, name)
        part(d, x + 2.5, 12.5, 16, "api")
        part(d, x + 2.5, 3.5, 16, rows, color)
        d.arrow(x + 10.5, 12.1, x + 10.5, 9.7)
    d.arrow(21, 32.1, 13, 24.9)
    d.arrow(28, 32.1, 36, 24.9)

    d.text(75.5, 42.3, "파드를 나누면", size=11.5)
    d.box(65, 32.5, 21, 6, P["green"])
    d.text(75.5, 35.5, "서비스 farm-api", size=10)
    for x in (55, 79):
        pod(d, x, 16.5, 17, 10.5, "파드")
        part(d, x + 2, 17.8, 13, "api", h=5)
    d.arrow(72, 32.1, 65, 27.4)
    d.arrow(79, 32.1, 86, 27.4)
    pod(d, 67, 1.5, 17, 10.5, "파드")
    part(d, 69, 2.8, 13, "db: 기록 2건", "brown", h=5)
    d.arrow(63.5, 16.1, 70, 12.4)
    d.arrow(87.5, 16.1, 81, 12.4)


diagram("17-app-and-db", draw, w=11, h=4.9, ymax=44.6)
