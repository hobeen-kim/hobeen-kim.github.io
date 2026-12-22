"""CH10 5절 앱에 맞는 흐름 고르기 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def ask(y, s):
        d.box(1.5, y, 26, 7.6, P["bg"], ec=P["accent"], lw=1.8)
        d.text(14.5, y + 3.8, s, size=10.8)

    def flow(y, h, s):
        d.box(37, y, 23, h, P["purple"])
        d.text(48.5, y + h / 2, s, size=10.8)

    def app(y, s):
        d.box(77.5, y, 21, 7.6, P["blue"])
        d.text(88, y + 3.8, s, size=10.6)

    ask(36, "로그인할 사람이\n있는가?")
    ask(20.6, "그 기기에서 브라우저를\n열 수 있는가?")
    flow(36, 7.6, "Client Credentials")
    flow(18.4, 12, "인가 코드 흐름\n+ PKCE")
    flow(2, 9.6, "기기 인증 흐름\n+ 대책")
    app(36, "밭 통계 배치")
    app(25.6, "새싹농장 웹\n수확일지")
    app(15.6, "새싹농장 앱")
    app(3, "트랙터 단말기")

    d.arrow(27.9, 39.8, 36.6, 39.8)
    d.text(32.2, 41.4, "없다", size=10)
    d.arrow(14.5, 35.7, 14.5, 28.6)
    d.text(17.3, 32.1, "있다", size=10)
    d.arrow(27.9, 24.4, 36.6, 24.4)
    d.text(32.2, 26.0, "있다", size=10)
    d.ax.plot([14.5, 14.5, 30.2], [20.3, 6.8, 6.8], color=P["accent"], lw=1.8, zorder=3)
    d.arrow(30, 6.8, 36.6, 6.8)
    d.text(17.3, 13.4, "없다", size=10)

    d.arrow(60.4, 39.8, 77.1, 39.8, color=P["edge"])
    d.arrow(60.4, 26.6, 77.1, 29.6, color=P["edge"])
    d.text(68.6, 31.8, "서버가 있다:\n클라이언트 인증도", size=9.6, color=P["dim"])
    d.arrow(60.4, 22.2, 77.1, 19.2, color=P["edge"])
    d.text(68.6, 18.2, "서버가 없다", size=9.6, color=P["dim"])
    d.arrow(60.4, 6.8, 77.1, 6.8, color=P["edge"])


diagram("10-choose-flow", draw, w=9.8, h=4.6, ymax=45.6)
