"""07장 4절: 컨테이너 안의 localhost는 자기 자신이고, 노트북은 host.docker.internal로 부른다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 2, 96, 39, P["chip"])
    d.text(4, 38.4, "노트북", size=11, ha="left")

    d.box(6, 7, 45, 27, P["blue"])
    d.text(8, 31, "컨테이너 farm-api", size=10.5, ha="left")
    d.box(9, 14.5, 15, 9, P["bg"])
    d.text(16.5, 19, "wget", size=10.5)
    d.path([(16.5, 14.1), (16.5, 10), (39.5, 10), (39.5, 14.1)], color=P["orange"])
    d.text(28, 12, "localhost:9000", size=9.5)
    d.box(31, 14.5, 17, 9, P["bg"])
    d.text(39.5, 19, "이 안의 9000번\n아무도 없다", size=9.5)

    d.box(74, 13, 20, 12, P["gray"])
    d.text(84, 19, "날씨 서버\n노트북의 9000번", size=10)
    d.path([(16.5, 23.9), (16.5, 28), (84, 28), (84, 25.4)])
    d.text(62.5, 30, "host.docker.internal:9000", size=9.5)


diagram("07-localhost", draw, w=9.5, h=4.1, ymax=43)
