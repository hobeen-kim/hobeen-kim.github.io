"""19장 1절: kubelet이 묻는 세 가지와, 답이 없을 때 하는 일 (light/dark PNG)."""
from _common import diagram

# 프로브, 묻는 말, 언제 묻나, 답이 없으면, 색
ROWS = [
    ("startup", "다 떴나?", "뜨는 동안만", "다시 시작한다", "brown"),
    ("readiness", "요청을 받아도 되나?", "사는 내내", "요청을 보내지 않는다", "green"),
    ("liveness", "살아 있나?", "사는 내내", "다시 시작한다", "purple"),
]


def draw(d):
    P = d.P
    d.box(1, 8, 13, 22, P["chip"])
    d.text(7.5, 19, "kubelet", size=11.5)
    d.text(48, 35, "묻는 말", size=10, color=P["dim"])
    d.text(86, 35, "답이 없으면", size=10, color=P["dim"])
    for i, (name, ask, when, then, color) in enumerate(ROWS):
        y = 24 - i * 11
        d.box(26, y, 44, 8, P[color])
        d.text(29, y + 5.4, name, size=11.5, ha="left")
        d.text(29, y + 2.4, when, size=9, ha="left", color=P["text"])
        d.text(56, y + 4, ask, size=11)
        d.box(76, y, 22, 8, P["bg"], ec=P["orange"])
        d.text(87, y + 4, then, size=10.5)
        d.arrow(14.5, 19 + (1 - i) * 5, 25.5, y + 4)
        d.arrow(70.5, y + 4, 75.5, y + 4, color=P["orange"])


diagram("19-three-questions", draw, w=11, h=4.1, ymax=37)
