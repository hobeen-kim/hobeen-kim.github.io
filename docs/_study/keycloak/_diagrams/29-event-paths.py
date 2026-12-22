"""CH29 1절 이벤트 한 건이 DB, 서버 로그, 지표로 갈라지는 길 (light/dark PNG)."""
from _common import Line2D, diagram


def draw(d):
    P = d.P
    d.box(1.5, 27, 17, 9, P["gray"])
    d.text(10, 31.5, "사용자가 한 일\n(로그인, 비밀번호 변경)", size=9.4)
    d.box(1.5, 12, 17, 9, P["gray"])
    d.text(10, 16.5, "관리자가 한 일\n(역할 주기, 설정 변경)", size=9.4)
    d.box(27, 15, 15, 18, P["purple"])
    d.text(34.5, 24, "Keycloak이\n이벤트를\n만든다", size=10.4)
    d.arrow(18.9, 31, 26.6, 27, lw=1.6)
    d.arrow(18.9, 17, 26.6, 21, lw=1.6)
    rows = [
        (35, "DB에 저장", "이벤트 저장을 켜야", False, "관리 콘솔의 Events", "누가, 언제, 무엇을"),
        (19, "서버 로그", "처음부터 실패만", True, "로그를 모으는 곳", "콘솔에서 지워도 남는 사본"),
        (3, "지표로 세기", "사용자 이벤트만", False, "Prometheus", "몇 건인지. 누구인지는 모른다"),
    ]
    for y, name, cond, on, dest, use in rows:
        d.box(52, y, 18, 10, P["chip"])
        d.text(61, y + 6.8, name, size=10.4)
        d.text(61, y + 3, cond, size=8.8, color=P["dim"])
        d.box(78, y, 20.5, 10, P["bg"])
        d.text(88.2, y + 6.8, dest, size=10)
        d.text(88.2, y + 3, use, size=8.6, color=P["dim"])
        ls = "-" if on else "--"
        d.arrow(42.4, 24 + (y - 19) * 0.32, 51.6, y + 5, lw=1.6, ls=ls)
        d.arrow(70.4, y + 5, 77.6, y + 5, lw=1.6, ls="--")
    d.legend([
        Line2D([], [], color=P["accent"], lw=1.6, label="처음부터 켜져 있다"),
        Line2D([], [], color=P["accent"], lw=1.6, ls="--", label="켜야 생긴다"),
    ], loc="lower left", anchor=(0.01, 0.0), fontsize=9)


diagram("29-event-paths", draw, w=11, h=4.8, ymax=48)
