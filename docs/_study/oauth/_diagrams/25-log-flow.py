"""CH25 5절 흩어진 기록을 한곳에 모아 찾고 알리는 구조 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    for y, s, c in ((32.4, "인가 서버\n(로그인, 갱신, 설정 변경)", "purple"), (20.0, "새싹농장 웹\n(콜백 실패, 오류)", "blue"),
                    (7.6, "새싹농장 API\n(고친 요청, 거절한 요청)", "green")):
        d.box(2, y - 4.3, 27, 8.6, P[c])
        d.text(15.5, y, s, size=10.5)
        d.arrow(29.6, y, 38.2, 20.0 + (y - 20.0) * 0.22)
    d.box(38.8, 15.0, 17.4, 10.0, P["chip"])
    d.text(47.5, 20.0, "모으기\n(토큰이 섞였으면\n여기서 가린다)", size=10)
    d.arrow(56.8, 20.0, 63.0, 20.0)
    d.box(63.6, 15.0, 13.0, 10.0, P["chip"])
    d.text(70.1, 20.0, "따로 둔\n저장소", size=10.5)
    for y, s in ((30.0, "찾기\n(sid 하나로)"), (10.0, "알림\n(수상한 움직임)")):
        d.box(83.0, y - 4.6, 15.6, 9.2, P["gray"])
        d.text(90.8, y, s, size=10.5)
        d.arrow(77.2, 20.0 + (y - 20.0) * 0.22, 82.4, y - (y - 20.0) * 0.24)


diagram("25-log-flow", draw, w=10.5, h=4.1, ymax=40)
