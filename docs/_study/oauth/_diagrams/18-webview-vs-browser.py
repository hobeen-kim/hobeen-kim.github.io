"""CH18 1절 웹뷰와 시스템 브라우저에서 비밀번호가 드러나는 곳 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def login(x, y, w):
        d.box(x, y, w, 11, P["purple"])
        d.text(x + w / 2, y + 7.6, "인가 서버의 로그인 화면", size=11.5)
        d.text(x + w / 2, y + 3.4, "비밀번호, 로그인 쿠키", size=11)

    # 왼쪽: 로그인 화면이 앱 안에 있다
    d.text(24, 40.5, "웹뷰에 띄우면", size=12.5)
    d.box(3, 2, 42, 36, P["blue"])
    d.text(24, 35, "새싹농장 앱", size=11.5)
    d.box(7, 15, 34, 17, P["gray"])
    d.text(24, 29.3, "웹뷰", size=11.5)
    login(9.5, 16.5, 29)
    d.box(13, 4, 22, 6, P["chip"])
    d.text(24, 7, "앱의 코드", size=11.5)
    d.arrow(24, 16.5, 24, 10.2, color=P["orange"])
    d.text(25.5, 12.5, "모두 읽을 수 있다", size=10.5, color=P["orange"], ha="left")

    # 오른쪽: 로그인 화면이 앱 밖에 있다
    d.text(76, 40.5, "시스템 브라우저에 띄우면", size=12.5)
    d.box(55, 15, 42, 23, P["gray"])
    d.text(76, 34, "시스템 브라우저", size=11.5)
    login(61.5, 18.5, 29)
    d.box(55, 2, 42, 8, P["blue"])
    d.text(76, 6, "새싹농장 앱", size=11.5)
    d.arrow(76, 15, 76, 10.2)
    d.text(77.5, 12.5, "인가 코드만 받는다", size=10.5, color=P["accent"], ha="left")


diagram("18-webview-vs-browser", draw, w=10.5, h=4.8, ymax=43)
