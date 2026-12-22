"""CH22 3절 브라우저와 컨테이너가 같은 Keycloak을 다른 이름으로 부르는 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(34, 1.6, 64, 41, P["chip"])
    d.text(66, 39.6, "컨테이너끼리 통하는 네트워크", size=10.5, color=P["dim"])
    d.box(2, 21, 15, 9, P["gray"])
    d.text(9.5, 25.5, "브라우저\n(민지)", size=10.8)

    d.box(38, 5, 23, 31, P["purple"])
    d.text(49.5, 32.6, "Keycloak", size=11.2)
    d.box(40, 22.6, 19, 5.8, P["bg"])
    d.text(49.5, 25.5, "localhost:8180", size=10.3)
    d.box(40, 14.6, 19, 5.8, P["bg"])
    d.text(49.5, 17.5, "keycloak:8080", size=10.3)
    d.box(40, 6.8, 19, 5.4, P["bg"], ec=P["orange"], lw=1.6)
    d.text(49.5, 9.5, "iss에 적는 이름은 하나", size=9.4)

    d.box(80, 25, 15, 9, P["blue"])
    d.text(87.5, 29.5, "새싹농장\n웹", size=10.8)
    d.box(80, 6.5, 15, 9, P["green"])
    d.text(87.5, 11, "새싹농장\nAPI", size=10.8)

    d.arrow(17.8, 25.5, 39.2, 25.5)
    d.text(26, 28, "로그인 화면", size=10)
    d.arrow(79.2, 28.4, 60, 18.8)
    d.text(66.6, 27.4, "토큰,\n사용자 정보", size=10)
    d.arrow(79.2, 11.6, 60, 16.4)
    d.text(69.6, 11, "공개 키", size=10)


diagram("22-two-names", draw, w=10.5, h=4.6, ymax=44)
