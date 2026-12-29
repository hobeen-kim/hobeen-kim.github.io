"""05장 3절: 끝내라는 신호는 1번 프로세스에게만 간다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 왼쪽: 앱이 1번
    d.text(24, 43.6, "앱이 1번일 때", size=11.5)
    d.box(15, 34.4, 18, 5.6, P["gray"])
    d.text(24, 37.2, "docker stop", size=10)
    d.box(4, 6.5, 40, 21, P["chip"])
    d.text(6, 24.8, "컨테이너", size=9.5, ha="left", color=P["dim"])
    d.box(13, 12, 22, 8.6, P["blue"])
    d.text(24, 16.3, "1번\npython app.py", size=10)
    d.arrow(24, 34, 24, 21.2)
    d.text(25.6, 30.8, "SIGTERM", size=9.5, ha="left", color=P["accent"])
    d.text(24, 3, "하던 요청을 끝내고 곧바로 종료 (0)", size=10, color=P["accent"])

    # 오른쪽: 셸이 1번
    d.text(76, 43.6, "셸이 1번일 때", size=11.5)
    d.box(54.2, 34.4, 18, 5.6, P["gray"])
    d.text(63.2, 37.2, "docker stop", size=10)
    d.box(54, 6.5, 44, 21, P["chip"])
    d.text(96, 24.8, "컨테이너", size=9.5, ha="right", color=P["dim"])
    d.box(55.5, 12, 15.5, 8.6, P["blue"])
    d.text(63.2, 16.3, "1번\nsh start.sh", size=10)
    d.box(81.5, 12, 15.5, 8.6, P["blue"])
    d.text(89.2, 16.3, "7번\npython app.py", size=10)
    d.arrow(63.2, 34, 63.2, 21.2)
    d.text(64.8, 30.8, "SIGTERM", size=9.5, ha="left", color=P["accent"])
    d.arrow(71.6, 16.3, 81, 16.3, color=P["orange"], ls="--")
    d.text(76.2, 10, "전하지 않음", size=9.5, color=P["orange"])
    d.text(76.2, 16.3, "x", size=16, color=P["orange"], weight="bold")
    d.text(76, 3, "10초 뒤 SIGKILL로 강제 종료 (137)", size=10, color=P["orange"])


diagram("05-signal", draw, w=11, h=4.9, ymax=46)
