"""CH11 2절 토큰이 서버에 들어오는 두 길 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def panel(x, title, left, tail, color):
        d.box(x, 1.6, 46, 45, P["chip"])
        d.text(x + 23, 43.2, title, size=11.5)
        d.box(x + 3, 30.6, 14, 7.2, P["gray"])
        d.text(x + 10, 34.2, left, size=10.5)
        d.box(x + 29, 30.6, 14, 7.2, P["blue"])
        d.text(x + 36, 34.2, "수확일지\n서버", size=10.5)
        d.box(x + 5, 4.2, 36, 6.2, P["bg"], ec=color, lw=1.6)
        d.text(x + 23, 7.3, tail, size=10.5)

    # 바깥에서 건네받은 토큰
    panel(2, "바깥에서 건네받은 토큰", "사용자의\n기기", "로그인의 증거가 되지 못한다", P["orange"])
    d.arrow(19.4, 34.2, 30.6, 34.2, color=P["orange"])
    d.text(25, 36.6, "액세스 토큰", size=10)
    d.text(25, 20.6, "누가 어느 앱에서 받아 온\n토큰인지 알 수 없다", size=10.5, color=P["dim"])

    # 서버가 코드를 바꿔 받은 토큰
    panel(52, "서버가 코드를 직접 바꿔 받은 토큰", "사용자의\n브라우저", "남의 토큰이 섞이지 않는다", P["accent"])
    d.arrow(69.4, 34.2, 80.6, 34.2)
    d.text(75, 36.4, "코드", size=10)
    d.box(81, 14.4, 14, 6.4, P["purple"])
    d.text(88, 17.6, "인가 서버", size=10.5)
    d.arrow(86, 30.2, 86, 21.2)
    d.arrow(90.4, 21.2, 90.4, 30.2)
    d.text(84.8, 25.8, "코드와 시크릿", size=10, ha="right")
    d.text(91.4, 25.8, "토큰", size=10, ha="left")
    d.text(66, 18.6, "코드를 받기로 한 앱에만\n토큰을 준다", size=10.5, color=P["dim"])


diagram("11-token-path", draw, w=10.5, h=4.9, ymax=48)
