"""62장 1절: 손님의 요청이 게이트웨이를 지나 farm-web, farm-api, 데이터베이스로 가는 전체 그림 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 28, 11, 10, P["gray"])
    d.text(6.5, 33, "손님\n(민지)", size=10.5)

    d.box(16, 21.5, 15.5, 22, P["bg"])
    d.text(17.4, 41, "traefik", size=9.5, ha="left", color=P["dim"])
    d.box(18, 25, 11.5, 13, P["green"])
    d.text(23.75, 31.5, "Traefik\n(게이트웨이)", size=9.5)

    d.box(36, 3, 46, 40.5, P["bg"])
    d.text(37.4, 41, "farm", size=9.5, ha="left", color=P["dim"])

    d.box(39, 28, 15, 10, P["blue"])
    d.text(46.5, 33, "farm-web\n파드 둘", size=10.5)
    d.box(62, 28, 17, 10, P["blue"])
    d.text(70.5, 33, "farm-api\n파드 둘에서 셋", size=10.5)
    d.box(39, 5.5, 15, 10, P["blue"])
    d.text(46.5, 10.5, "field-stats\n새벽 세 시", size=10.5)
    d.box(62, 5.5, 17, 10, P["brown"])
    d.text(70.5, 10.5, "farm-db-0\n디스크 1Gi", size=10.5)

    d.box(86, 5.5, 13, 10, P["brown"])
    d.text(92.5, 10.5, "관리형\nPostgreSQL", size=10)

    d.arrow(12.4, 33, 17.6, 33)
    d.arrow(29.9, 34, 38.6, 34)
    d.text(33.8, 36.4, "farm.…", size=9, color=P["dim"])
    d.arrow(54.4, 33, 61.6, 33)
    d.text(58, 35, "/api/", size=9, color=P["dim"])
    d.path([(29.9, 28), (33.8, 28), (33.8, 23), (65, 23), (65, 27.6)])
    d.text(46.5, 24.8, "api.…", size=9, color=P["dim"])
    d.path([(54.4, 10.5), (58, 10.5), (58, 19.5), (69, 19.5), (69, 27.6)])
    d.arrow(75, 27.6, 75, 15.9)
    d.path([(79.4, 33), (92.5, 33), (92.5, 15.9)], color=P["violet"])
    d.text(90.5, 35, "운영에서는", size=9, color=P["violet"])


diagram("62-whole", draw, w=12, h=5.2, ymax=46)
