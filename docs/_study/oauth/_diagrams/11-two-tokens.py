"""CH11 4절 ID 토큰과 액세스 토큰을 읽는 쪽 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2.5, 3, 16, 30, P["purple"])
    d.text(10.5, 18, "새싹농장\n인가 서버", size=11)
    d.box(42, 3, 25, 30, P["blue"])
    d.text(54.5, 30.2, "수확일지", size=11)
    d.box(44.5, 18.4, 20, 8.2, P["bg"])
    d.text(54.5, 22.5, "읽고 확인해서\n민지를 로그인시킨다", size=10)
    d.box(44.5, 5.6, 20, 8.2, P["bg"])
    d.text(54.5, 9.7, "열어 보지 않고\n요청에 싣는다", size=10)
    d.box(84, 3, 13.5, 13.4, P["green"])
    d.text(90.75, 9.7, "새싹농장\nAPI\n(읽고 확인)", size=10.5)

    d.arrow(19, 22.5, 44, 22.5)
    d.text(30.5, 24.7, "ID 토큰", size=10.5)
    d.text(30.5, 20.3, "aud: harvest-diary", size=9.8, color=P["dim"])
    d.arrow(19, 9.7, 44, 9.7)
    d.text(30.5, 11.9, "액세스 토큰", size=10.5)
    d.text(30.5, 7.5, "aud: farm-api", size=9.8, color=P["dim"])
    d.arrow(65, 9.7, 83.6, 9.7)
    d.text(74.6, 11.9, "액세스 토큰", size=10.5)


diagram("11-two-tokens", draw, w=10.5, h=3.7, ymax=36)
