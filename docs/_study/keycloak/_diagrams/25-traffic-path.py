"""CH25 3절 밖에서 온 요청이 Pod까지 가는 길과 막히는 길 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(26.6, 2, 55.9, 41.5, P["chip"])
    d.text(29, 40.4, "쿠버네티스", size=10.6, ha="left", color=P["dim"])

    d.box(1.5, 21.5, 14, 13, P["gray"])
    d.text(8.5, 28, "브라우저와\n앱 서버", size=10.4)
    d.box(31, 20, 15.5, 16, P["gray"], ec=P["accent"], lw=1.8)
    d.text(38.75, 28, "Ingress\n(TLS를 푼다)", size=10.6)
    d.box(61, 19, 18.5, 18, P["purple"])
    d.text(70.25, 28, "Keycloak Pod\n(8080에서\n듣는다)", size=10.6)
    d.box(87, 21.5, 11.5, 13, P["chip"])
    d.text(92.75, 28, "DB", size=11)
    d.box(31, 5, 15.5, 8.6, P["gray"])
    d.text(38.75, 9.3, "다른 Pod", size=10)

    # 열어 둔 길
    d.arrow(16, 31.6, 30.4, 31.6)
    d.text(20.3, 33.8, "HTTPS", size=9.8)
    d.arrow(47.1, 28, 60.4, 28)
    d.text(53.7, 30.2, "HTTP", size=9.8)
    d.text(53.7, 25.6, "X-Forwarded-*", size=9, color=P["dim"])
    d.arrow(80.1, 28, 86.4, 28)

    # 막힌 길
    d.arrow(16, 24.4, 29, 24.4, color=P["orange"], ls="--")
    d.text(29.9, 24.4, "x", size=13, color=P["orange"], weight="bold")
    d.text(16.4, 20.6, "/admin/\n/realms/master/", size=9.4, color=P["orange"], ha="left")
    d.arrow(47.1, 9.3, 68.6, 16.4, color=P["orange"], ls="--")
    d.text(70, 17, "x", size=13, color=P["orange"], weight="bold")
    d.text(60.5, 8.6, "NetworkPolicy가 막는다", size=9.4, color=P["orange"], ha="left")


diagram("25-traffic-path", draw, w=11, h=4.8, ymax=45)
