"""36장 2절: Traefik은 규칙과 파드의 주소를 읽어 두고, 요청은 파드로 바로 넘긴다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(31, 40, 38, 14, P["purple"])
    d.text(50, 50.8, "API 서버", size=10.5)
    for x, label in ((32.5, "인그레스\n(규칙)"), (44.7, "서비스\n(뒤의 파드)"), (56.9, "시크릿\n(인증서)")):
        d.box(x, 41.5, 10.8, 6.8, P["bg"])
        d.text(x + 5.4, 44.9, label, size=8.8)
    d.arrow(50, 39.6, 50, 30.4, ls="--")
    d.text(51.3, 35, "지켜보다가 제 설정을 맞춘다", size=9.2, color=P["dim"], ha="left")

    d.box(1, 18.5, 11, 9, P["gray"])
    d.text(6.5, 23, "손님", size=10.5)
    d.box(20, 18.5, 13, 9, P["green"])
    d.text(26.5, 23, "로드밸런서", size=10.2)
    d.box(41, 16, 18, 14, P["blue"], ec=P["accent"], lw=2)
    d.text(50, 23, "Traefik 파드\n(인그레스 컨트롤러)", size=10)
    d.arrow(12.4, 23, 19.6, 23)
    d.arrow(33.4, 23, 40.6, 23)

    d.box(79, 11, 20, 24, P["chip"])
    d.text(89, 32, "farm 네임스페이스", size=9.5, color=P["dim"])
    for y in (22.5, 13.5):
        d.box(81.5, y, 15, 6.5, P["blue"])
        d.text(89, y + 3.25, "farm-web 파드", size=9.8)
        d.arrow(59.4, 23 + (y - 18) * 0.25, 81.1, y + 3.25)


diagram("36-controller", draw, w=11.5, h=5, ymax=56)
