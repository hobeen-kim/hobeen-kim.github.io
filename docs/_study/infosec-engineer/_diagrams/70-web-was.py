"""CH70 1절 웹 서버와 WAS가 요청을 나눠 맡는 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 17, 15, 12, P["gray"])
    d.text(8.5, 23, "브라우저\n(민지)", size=12)

    # web 서버 한 대
    d.box(33, 2, 44, 43, P["chip"])
    d.text(55, 42.2, "web (192.168.10.10)", size=12, weight="bold")
    d.box(36, 17, 17, 12, P["blue"], ec=P["accent"], lw=2.2)
    d.text(44.5, 23, "웹 서버\nApache\n80번, 443번", size=11.5)
    d.box(59, 5, 16, 11, P["green"])
    d.text(67, 10.5, "파일\nHTML, CSS, 그림", size=11.5)
    d.box(59, 28, 16, 11, P["blue"])
    d.text(67, 33.5, "WAS\nTomcat\n127.0.0.1:8080", size=11.5)

    d.box(85, 28, 14, 11, P["green"])
    d.text(92, 33.5, "db\n192.168.20.10", size=11.5)

    d.arrow(16.4, 20.4, 35.6, 20.4, color=P["dim"])
    d.text(26, 18.2, "1  /css/site.css", size=11)
    d.arrow(16.4, 25.8, 35.6, 25.8)
    d.text(26, 28.0, "2  /orders", size=11)

    d.path([(49, 16.6), (49, 10.5), (58.6, 10.5)], color=P["dim"])
    d.text(53.6, 8.3, "1  꺼내 준다", size=11)
    d.path([(49, 29.4), (49, 33.5), (58.6, 33.5)])
    d.text(53.4, 35.7, "2  넘긴다", size=11)
    d.arrow(75.4, 33.5, 84.6, 33.5)
    d.text(80, 35.7, "2  조회", size=11)


diagram("70-web-was", draw, w=11.5, h=5.3, ymax=46)
