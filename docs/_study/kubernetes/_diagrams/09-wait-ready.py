"""09장 3절: 이름만 적은 depends_on과 service_healthy를 적은 depends_on의 차이 (light/dark PNG)."""
from _common import diagram


def row(d, y, title, ready, api, gap):
    """한 벌: 위는 farm-db, 아래는 farm-api의 시간 막대. ready와 api는 준비된 때와 뜬 때의 x 자리."""
    P = d.P
    d.text(2, y + 15.6, title, size=11, ha="left")
    left, right = 16, 97
    d.text(14, y + 9.9, "farm-db", size=10.5, ha="right")
    d.box(left, y + 7.6, ready - left, 4.8, P["gray"])
    d.text((left + ready) / 2, y + 9.9, "데이터베이스를 만드는 중", size=9.5)
    d.box(ready, y + 7.6, right - ready, 4.8, P["green"])
    d.text((ready + right) / 2, y + 9.9, "접속을 받는다", size=9.5)

    d.text(14, y + 2.9, "farm-api", size=10.5, ha="right")
    if gap:
        d.box(api, y + 0.6, ready - api, 4.8, P["bg"], ec=P["orange"], lw=2)
        d.text((api + ready) / 2, y + 2.9, "떠 있지만 요청은 실패", size=9.5)
        d.box(ready, y + 0.6, right - ready, 4.8, P["blue"])
        d.text((ready + right) / 2, y + 2.9, "요청에 답한다", size=9.5)
    else:
        d.box(api, y + 0.6, right - api, 4.8, P["blue"])
        d.text((api + right) / 2, y + 2.9, "요청에 답한다", size=9.5)
        d.path([(ready + 1.5, y + 7.3), (ready + 1.5, y + 3), (api - 0.4, y + 3)], color=P["accent"])


def draw(d):
    P = d.P
    row(d, 23.5, "이름만 적은 depends_on", 60, 24, True)
    row(d, 3.5, "condition: service_healthy", 60, 67, False)
    d.arrow(16, 1.4, 97, 1.4, color=P["dim"], lw=1.2)
    d.text(14, 1.4, "시간", size=9.5, color=P["dim"], ha="right")


diagram("09-wait-ready", draw, w=10, h=4.6, ymax=41)
