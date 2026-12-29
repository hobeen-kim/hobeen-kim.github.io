"""45장 5절: 컨테이너 안의 0번부터 65535번이 노드에서는 200000번부터의 아무 권한 없는 번호로 바뀐다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 2, 38, 27, P["blue"])
    d.text(20.5, 26, "컨테이너가 보는 번호", size=10.5)
    d.box(52, 2, 46.5, 27, P["chip"])
    d.text(75.25, 26, "노드가 보는 번호", size=10.5)

    d.box(5, 15.5, 31, 6, P["bg"], ec=P["accent"])
    d.text(20.5, 18.5, "0번 (root)", size=10.5)
    d.box(5, 5.5, 31, 6, P["bg"])
    d.text(20.5, 8.5, "1번부터 65535번", size=10.5)

    d.box(55, 15.5, 18, 6, P["bg"], ec=P["accent"])
    d.text(64, 18.5, "200000번", size=10.5)
    d.box(55, 5.5, 18, 6, P["bg"])
    d.text(64, 8.5, "200001번부터\n265535번", size=9.5)
    d.box(79, 9, 16.5, 9, P["brown"])
    d.text(87.25, 13.5, "/etc 의 파일\n주인 0번", size=10)

    d.arrow(36.4, 18.5, 54.6, 18.5)
    d.arrow(36.4, 8.5, 54.6, 8.5)
    d.arrow(73.4, 17.3, 78.6, 14.6, color=P["orange"], ls="--")
    d.text(77.6, 19.9, "거절", size=9.5, color=P["orange"])


diagram("45-user-namespace", draw, w=11, h=3.4, ymax=31)
