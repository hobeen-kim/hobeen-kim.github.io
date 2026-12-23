"""CH71 2절 SQL 인젝션의 갈래: 공격자가 답을 받는 세 길 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 1.5, 14, 29, P["brown"])
    d.text(8, 16, "공격자", size=13)
    d.box(56, 10.5, 15, 20, P["blue"])
    d.text(63.5, 20.5, "web\n(앱)", size=13)
    d.box(84, 10.5, 15, 20, P["green"])
    d.text(91.5, 20.5, "db", size=13)

    d.arrow(15.5, 27.6, 55.5, 27.6, color=P["orange"])
    d.text(35.5, 29.6, "SQL을 끼워 넣은 요청", size=11.5)
    d.arrow(71.5, 23.5, 83.5, 23.5, color=P["orange"])
    d.arrow(83.5, 17.5, 71.5, 17.5)

    d.arrow(55.5, 20.8, 15.5, 20.8)
    d.text(35.5, 22.8, "대역 안: 화면에 답이 찍힌다", size=11.5)
    d.arrow(55.5, 14.0, 15.5, 14.0, ls="--")
    d.text(35.5, 16.0, "추론: 화면이 달라지거나 늦게 온다", size=11.5)

    d.box(20, 1.5, 31, 6.4, P["brown"])
    d.text(35.5, 4.7, "공격자의 DNS나 웹 서버", size=11.5)
    d.path([(91.5, 10.0), (91.5, 4.7), (51.5, 4.7)], color=P["violet"])
    d.text(71.5, 6.7, "대역 밖: 값을 실어 보내게 한다", size=11.5)
    d.arrow(19.5, 4.7, 15.5, 4.7, color=P["violet"])


diagram("71-sqli-channels", draw, w=11.5, h=3.7, ymax=32)
