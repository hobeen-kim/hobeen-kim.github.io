"""CH23 5절 이미지 하나를 자리마다 다른 설정으로 띄우기 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 10, 21, 20, P["chip"])
    d.text(12, 25.6, "빌드할 때 정한 것", size=10.6)
    d.text(12, 18.2, "DB의 종류\n상태 확인, 지표\n기능, 확장 jar", size=10, color=P["dim"])
    d.box(37, 12, 17, 16, P["purple"])
    d.text(45.5, 20, "이미지 하나\n(빌드 끝)", size=10.6)
    d.arrow(23, 20, 36.5, 20)
    d.text(29.6, 22.4, "kc.sh build", size=9.4)
    rows = ((23.5, "시험 서버", "https://auth-test.saessak.example\n시험 DB의 주소와 계정"),
            (3.5, "운영 서버", "https://auth.saessak.example\n운영 DB의 주소와 계정"))
    for y, name, env in rows:
        d.box(66, y, 32.5, 13.5, P["purple"])
        d.text(82.2, y + 10.4, name, size=10.8)
        d.box(67.5, y + 1.2, 29.5, 6.8, P["bg"])
        d.text(82.2, y + 4.6, env, size=8.8)
    d.arrow(54.5, 22.5, 65.5, 29.5)
    d.arrow(54.5, 17.5, 65.5, 10.5)
    d.text(57.4, 31, "띄울 때\n정한 것", size=9.4, color=P["dim"])


diagram("23-build-run", draw, w=10.5, h=4.2, ymax=40)
