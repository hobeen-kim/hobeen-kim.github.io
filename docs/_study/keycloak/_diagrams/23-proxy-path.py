"""CH23 4절 요청이 프록시를 거쳐 들어오는 길과 주소 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(37, 1.5, 61.5, 43, P["chip"])
    d.text(39, 41.6, "내부망", size=10.5, color=P["dim"], ha="left")
    d.text(1.8, 41.6, "인터넷", size=10.5, color=P["dim"], ha="left")
    d.box(1.5, 21.5, 14, 12, P["gray"])
    d.text(8.5, 27.5, "민지의\n브라우저", size=10.6)
    d.box(42, 4.5, 15, 33, P["bg"], ec=P["accent"], lw=1.8)
    d.text(49.5, 33.8, "프록시", size=11.5)
    d.text(49.5, 21, "TLS를 풀고\n경로를 거른다", size=10, color=P["dim"])
    d.box(76, 4.5, 20, 33, P["purple"])
    d.text(86, 33.8, "Keycloak", size=11.5)
    d.box(78.5, 19.5, 15, 10.5, P["bg"])
    d.text(86, 24.7, "포트 8080\n로그인, 토큰", size=10)
    d.box(78.5, 6.5, 15, 10, P["bg"])
    d.text(86, 11.5, "포트 9000\n상태, 지표", size=10)

    d.arrow(16, 29.5, 41.5, 29.5)
    d.text(26.4, 32, "https://auth.saessak.example", size=9.4)
    d.text(26.4, 26.4, "/realms/  /resources/\n/.well-known/", size=9.2, color=P["dim"])
    d.arrow(16, 21.5, 39.2, 11.8, color=P["orange"], ls="--")
    d.text(40.6, 11.2, "x", size=15, color=P["orange"], weight="bold")
    d.text(19.5, 9.6, "밖에서 부른\n/admin/, /realms/master/", size=9.2, color=P["orange"])

    d.arrow(57.5, 24.7, 78, 24.7)
    d.text(66.6, 29, "HTTP\n+ X-Forwarded-*", size=9.4)
    d.arrow(57.5, 11.5, 78, 11.5, color=P["edge"], ls="--")
    d.text(66.6, 14, "/health/ready", size=9.4, color=P["dim"])


diagram("23-proxy-path", draw, w=11, h=4.8, ymax=46)
