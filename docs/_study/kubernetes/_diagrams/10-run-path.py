"""10장 1절: docker run의 부탁이 dockerd, containerd, shim, runc로 내려가는 길 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 20.5, 14, 10, P["gray"])
    d.text(8.5, 25.5, "docker 명령", size=11)

    # 서버: 늘 켜져 있는 둘과, 컨테이너마다 붙는 것
    d.box(21, 1.5, 77.5, 38, P["chip"])
    d.text(23.5, 36.6, "서버", size=11, ha="left")

    d.box(25, 20.5, 15, 10, P["bg"])
    d.text(32.5, 27.3, "dockerd", size=11.5)
    d.text(32.5, 23.4, "도커 엔진", size=9.5)

    d.box(47, 20.5, 15, 10, P["bg"])
    d.text(54.5, 27.3, "containerd", size=11.5)
    d.text(54.5, 23.4, "이미지, 지켜보기", size=9.5)

    # 컨테이너마다 하나씩
    d.box(67, 3.5, 29.5, 31, P["gray"])
    d.text(81.75, 32, "컨테이너마다", size=10)
    d.box(69.5, 21.5, 11, 8, P["bg"])
    d.text(75, 25.5, "shim", size=11.5)
    d.box(83.5, 21.5, 11, 8, P["bg"], ec=P["orange"])
    d.text(89, 27.1, "runc", size=11.5)
    d.text(89, 23.8, "시작시키고 끝남", size=8)
    d.box(69.5, 5.5, 25, 7.5, P["blue"])
    d.text(82, 9.2, "farm-api (python app.py)", size=10.5)

    d.arrow(15.9, 25.5, 24.6, 25.5)
    d.arrow(40.4, 25.5, 46.6, 25.5)
    d.arrow(62.4, 25.5, 69.1, 25.5)
    d.arrow(80.9, 25.5, 83.1, 25.5, color=P["orange"], ls="--")
    d.arrow(89, 21.1, 89, 13.4, color=P["orange"], ls="--")
    d.text(90.2, 17.2, "시작", size=9, color=P["orange"], ha="left")
    d.arrow(75, 21.1, 75, 13.4)
    d.text(73.8, 17.2, "곁을 지킴", size=9, color=P["accent"], ha="right")


diagram("10-run-path", draw, w=12, h=5, ymax=41)
