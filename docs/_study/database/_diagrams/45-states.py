"""45장 5절: 트랜잭션의 다섯 상태와 옮겨 가는 길 (light/dark PNG)."""
from _common import diagram


def node(d, x, y, name, eng, fc, w=21, h=7.4):
    d.box(x - w / 2, y - h / 2, w, h, d.P[fc])
    d.text(x, y + 1.3, name, size=11.5)
    d.text(x, y - 1.7, eng, size=9, color=d.P["dim"])


def draw(d):
    P = d.P
    top, bottom = 27.0, 7.0
    node(d, 12, 17.0, "활동", "Active", "purple", w=17)
    node(d, 47, top, "부분 완료", "Partially Committed", "purple")
    node(d, 87.5, top, "완료", "Committed", "green", w=19)
    node(d, 47, bottom, "실패", "Failed", "brown")
    node(d, 87.5, bottom, "철회", "Aborted", "gray", w=19)

    d.path([(12, 20.9), (12, top), (36.2, top)])
    d.text(24.5, top + 3.4, "마지막 문장까지\n실행하고 COMMIT", size=9.5)
    d.arrow(57.8, top, 77.7, top)
    d.text(67.8, top + 2.0, "기록이 디스크에 남음", size=9.5)
    d.path([(12, 13.1), (12, bottom), (36.2, bottom)], color=P["orange"])
    d.text(24.5, bottom - 2.2, "오류가 나거나 끊김", size=9.5)
    d.arrow(47, top - 4.0, 47, bottom + 4.0, color=P["orange"])
    d.text(48.8, 17.0, "디스크에 남기 전에 꺼짐", size=9.5, ha="left")
    d.arrow(57.8, bottom, 77.7, bottom, color=P["orange"])
    d.text(67.8, bottom + 2.0, "한 일을 모두 되돌림", size=9.5)


diagram("45-states", draw, w=10, h=3.5, xmax=100, ymax=35)
