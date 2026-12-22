"""CH05 4절 두 엔드포인트와 두 채널 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 4, 19, 42, P["blue"])
    d.text(11.5, 25, "수확일지\n(클라이언트)", size=11)
    d.box(74, 4, 24, 42, P["purple"])
    d.text(86, 25, "인가 서버", size=11)
    d.box(77, 32.5, 18, 9.5, P["bg"])
    d.text(86, 37.2, "인가\n엔드포인트", size=10)
    d.box(77, 8, 18, 9.5, P["bg"])
    d.text(86, 12.7, "토큰\n엔드포인트", size=10)

    d.box(39.5, 31.5, 17, 11.5, P["gray"])
    d.text(48, 37.2, "브라우저\n(민지)", size=11)

    d.arrow(21.6, 39.8, 38.9, 39.8)
    d.arrow(57.1, 39.8, 76.4, 39.8)
    d.arrow(76.4, 34.6, 57.1, 34.6)
    d.arrow(38.9, 34.6, 21.6, 34.6)
    d.text(30.2, 41.6, "이 주소로 가라", size=9.5)
    d.text(65.4, 41.6, "주소를 연다", size=9.5)
    d.text(65.4, 32.6, "돌아갈 주소 + 코드", size=9.5)
    d.text(30.2, 32.6, "코드를 들고 온다", size=9.5)
    d.text(48, 28.2, "프론트채널: 브라우저의 이동에 실어 전한다", size=10.5, color=P["accent"])

    d.arrow(21.6, 15.4, 76.4, 15.4, color=P["violet"])
    d.arrow(76.4, 10.2, 21.6, 10.2, color=P["violet"])
    d.text(48, 17.2, "코드 + 시크릿", size=9.5)
    d.text(48, 8.2, "액세스 토큰", size=9.5)
    d.text(48, 21, "백채널: 앱이 직접 요청한다", size=10.5, color=P["violet"])


diagram("05-channels", draw, w=10, h=5, ymax=50)
