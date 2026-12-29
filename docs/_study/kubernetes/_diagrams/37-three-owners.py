"""37장 1절: 클래스, 게이트웨이, 라우트를 맡는 사람이 다르다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    rows = (
        (43, "클러스터를 세운 사람", "한 번 정하고 만다"),
        (25.5, "소라 (운영)", "가끔 고친다"),
        (8, "개발자", "배포할 때마다 고친다"),
    )
    for y, who, often in rows:
        d.box(1, y, 22, 11, P["gray"])
        d.text(12, y + 7, who, size=10.5)
        d.text(12, y + 3.6, often, size=9)
    for y in (39.9, 22.4):
        d.ax.plot([1, 99], [y, y], color=P["edge"], lw=1.0, ls=":")

    d.box(47, 43, 30, 11, P["green"])
    d.text(62, 50.2, "GatewayClass traefik", size=10.5)
    d.text(62, 46.4, "어떤 프록시가 받나", size=9)
    d.box(47, 25.5, 30, 11, P["green"])
    d.text(62, 32.7, "Gateway farm", size=10.5)
    d.text(62, 28.9, "80번 문, 443번 문과 인증서", size=9)
    for x, name, desc in ((31, "HTTPRoute farm-web", "farm.saessak.example\n/, /api"),
                          (66, "HTTPRoute farm-api", "api.saessak.example\n/fields, /worklogs")):
        d.box(x, 6, 29, 13, P["green"])
        d.text(x + 14.5, 15.9, name, size=10.5)
        d.text(x + 14.5, 10.6, desc, size=9)
    d.arrow(62, 36.9, 62, 42.6)
    d.text(63.2, 38.2, "gatewayClassName", size=8.8, color=P["dim"], ha="left")
    d.arrow(46, 19.4, 55, 25.1)
    d.arrow(80, 19.4, 69, 25.1)
    d.text(62, 20.7, "parentRefs", size=8.8, color=P["dim"])


diagram("37-three-owners", draw, w=11, h=6, ymax=57)
