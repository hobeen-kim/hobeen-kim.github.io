"""CH31 3절 회계 프로그램에만 묶은 흐름이 만든 뒷길과, 흐름 하나로 합친 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 위: 앱에 흐름을 따로 묶었을 때
    d.text(1.6, 45.6, "회계 프로그램에 흐름을 따로 묶었을 때", size=10.5, color=P["dim"], ha="left")
    d.box(1.5, 29.5, 13, 10, P["gray"])
    d.text(8, 34.5, "소라의\n비밀번호만", size=10.5)
    d.box(27, 35, 24, 7.4, P["purple"])
    d.text(39, 38.7, "farm-stepup\n비밀번호, 번호", size=10.2)
    d.box(27, 24.8, 24, 7.4, P["purple"], ec=P["orange"])
    d.text(39, 28.5, "gate\n비밀번호, 직원인가", size=10.2)
    d.box(62.5, 29.5, 9.5, 10, P["chip"])
    d.text(67.2, 34.5, "로그인\n쿠키", size=10.2)
    d.box(83, 35, 15.5, 7.4, P["blue"])
    d.text(90.7, 38.7, "새싹농장 웹\n관리 콘솔", size=10.2)
    d.box(83, 24.8, 15.5, 7.4, P["blue"])
    d.text(90.7, 28.5, "회계 프로그램", size=10.2)
    d.arrow(15, 36, 26.4, 38.4)
    d.text(20.6, 39.4, "번호에서 막힘", size=9.2, color=P["dim"])
    d.arrow(15, 32.6, 26.4, 29, color=P["orange"])
    d.arrow(51.6, 28.6, 62, 32.2, color=P["orange"])
    d.arrow(72.6, 36, 82.4, 38.4, color=P["orange"])
    d.text(77.2, 39.6, "묻지 않음", size=9.2, color=P["orange"])
    d.arrow(72.6, 32.6, 82.4, 29)

    # 아래: 흐름 하나로 합쳤을 때
    d.text(1.6, 19.4, "흐름 하나로 합쳤을 때", size=10.5, color=P["dim"], ha="left")
    d.box(1.5, 4.2, 13, 10, P["gray"])
    d.text(8, 9.2, "소라의\n비밀번호만", size=10.5)
    d.box(27, 1.6, 45, 15.2, P["purple"])
    d.text(49.5, 14.4, "farm-stepup", size=10.6)
    d.box(28.8, 3.4, 19, 8.4, P["bg"])
    d.text(38.3, 7.6, "sign in\n비밀번호, 번호, 쿠키", size=9.8)
    d.box(53.4, 3.4, 16.8, 8.4, P["bg"])
    d.text(61.8, 7.6, "staff app\n직원인가", size=9.8)
    d.arrow(48.4, 7.6, 52.8, 7.6)
    d.box(83, 9.6, 15.5, 7.4, P["blue"])
    d.text(90.7, 13.3, "새싹농장 웹\n관리 콘솔", size=10.2)
    d.box(83, 0.8, 15.5, 7.4, P["blue"])
    d.text(90.7, 4.5, "회계 프로그램", size=10.2)
    d.arrow(15, 9.2, 26.4, 9.2)
    d.text(20.6, 11.2, "번호에서 막힘", size=9.2, color=P["dim"])
    d.arrow(72.6, 10.4, 82.4, 13)
    d.text(77.2, 14.6, "번호까지\n맞으면", size=9.2, color=P["dim"])
    d.arrow(72.6, 6.6, 82.4, 4.4)


diagram("31-staff-door", draw, w=11, h=5.4, ymax=48.4)
