"""CH17 4절 BFF 구조: 브라우저에는 세션 쿠키만, 토큰은 BFF의 세션에 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 5, 23, 22, P["gray"])
    d.text(13, 22.8, "민지의 브라우저", size=11)
    d.box(4, 7.5, 18, 10.5, P["bg"])
    d.text(13, 12.8, "새싹농장 화면\n+ 세션 쿠키", size=10)
    d.box(39, 2, 24, 28, P["blue"])
    d.text(51, 26.2, "BFF", size=12)
    d.text(51, 23.0, "(기밀 클라이언트)", size=9.4)
    d.box(41.5, 5, 19, 13.5, P["bg"])
    d.text(51, 11.8, "민지의 세션\n액세스 토큰\n리프레시 토큰", size=10)
    d.box(79, 21, 19, 10, P["purple"])
    d.text(88.5, 26, "인가 서버", size=11)
    d.box(79, 1.5, 19, 10, P["green"])
    d.text(88.5, 6.5, "새싹농장 API", size=11)

    d.arrow(25, 13, 38.6, 13, style="<|-|>")
    d.text(31.8, 15.4, "세션 쿠키", size=10)
    d.text(31.8, 10.6, "밭 목록", size=10)
    d.arrow(63.4, 25.4, 78.6, 25.4, style="<|-|>")
    d.text(71, 29.0, "시크릿과 코드로\n토큰을 받는다", size=9.6)
    d.arrow(63.4, 7, 78.6, 7, style="<|-|>")
    d.text(71, 9.4, "액세스 토큰", size=10)
    d.text(71, 4.6, "밭 목록", size=10)


diagram("17-bff-structure", draw, w=10.5, h=3.5, ymax=32.6)
