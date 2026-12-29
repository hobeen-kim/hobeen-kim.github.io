"""07장 2절: 도커가 연 포트로 온 패킷은 주소가 먼저 바뀌어 INPUT의 막는 규칙을 지나지 않는다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(18, 2, 80, 45, P["chip"])
    d.text(20, 44.5, "서버", size=11, ha="left")

    d.box(1, 20, 12.5, 9, P["gray"])
    d.text(7.25, 24.5, "다른\n컴퓨터", size=10.5)
    d.arrow(13.9, 24.5, 21.6, 24.5)

    d.box(22, 18, 19, 13, P["green"])
    d.text(31.5, 24.5, "도커의 규칙\n내가 연 포트인가?", size=10)

    # 위: 컨테이너로
    d.path([(31.5, 31.4), (31.5, 37.5), (50.6, 37.5)], color=P["orange"])
    d.text(40.5, 39.7, "예 (8000)", size=9.5)
    d.box(51, 33.5, 20, 8, P["bg"])
    d.text(61, 37.5, "FORWARD\n지나가는 패킷", size=10)
    d.arrow(71.4, 37.5, 77.6, 37.5, color=P["orange"])
    d.box(78, 33.5, 18, 8, P["blue"])
    d.text(87, 37.5, "farm-api\n172.17.0.3:8080", size=9.5)

    # 아래: 서버의 프로그램으로
    d.path([(31.5, 17.6), (31.5, 11.5), (50.6, 11.5)])
    d.text(40.5, 13.7, "아니요 (22, 9000)", size=9.5)
    d.box(51, 7.5, 20, 8, P["bg"], ec=P["accent"], lw=2.2)
    d.text(61, 11.5, "INPUT\nufw deny 8000", size=10)
    d.arrow(71.4, 11.5, 77.6, 11.5)
    d.box(78, 7.5, 18, 8, P["gray"])
    d.text(87, 11.5, "서버에서 바로\n도는 프로그램", size=9.5)


diagram("07-two-doors", draw, w=10.5, h=5.2, ymax=49)
