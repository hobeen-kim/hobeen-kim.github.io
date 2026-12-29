"""33장 4절: 셀렉터 없는 서비스는 연결을 넘겨주고, ExternalName은 다른 이름만 알려 준다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.text(2, 38.5, "셀렉터 없는 서비스", size=10.5, ha="left")
    d.box(2, 27, 20, 8, P["blue"])
    d.text(12, 31, "farm-web\nhttp://billing", size=9.5)
    d.box(38, 27, 24, 8, P["green"])
    d.text(50, 31, "서비스 billing\n80 → 8080", size=9.5)
    d.box(76, 27, 22, 8, P["gray"])
    d.text(87, 31, "옛 서버\n172.18.0.8:8080", size=9.5)
    d.arrow(22.4, 31, 37.7, 31)
    d.arrow(62.4, 31, 75.7, 31)

    d.text(2, 20.5, "ExternalName", size=10.5, ha="left")
    d.box(2, 5, 20, 8, P["blue"])
    d.text(12, 9, "farm-api\nrecords-db", size=9.5)
    d.box(38, 12, 24, 8, P["green"])
    d.text(50, 16, "클러스터의 DNS", size=9.5)
    d.box(76, 5, 22, 8, P["gray"])
    d.text(87, 9, "관리형 데이터베이스\ndb.saessak.example", size=9.5)
    d.arrow(22.4, 12, 37.7, 17, lw=1.5)
    d.arrow(37.7, 14, 22.4, 9.8, lw=1.5, ls="--", color=P["dim"])
    d.text(31, 18.3, "주소가 뭐지?", size=9, color=P["dim"])
    d.text(33.5, 9.6, "그 이름은 db.saessak.example", size=9, color=P["dim"], ha="left")
    d.arrow(22.4, 6.2, 75.7, 6.2)
    d.text(50, 4.2, "직접 연결한다", size=9, color=P["dim"])


diagram("33-outside-names", draw, w=10, h=4.1, ymax=41)
