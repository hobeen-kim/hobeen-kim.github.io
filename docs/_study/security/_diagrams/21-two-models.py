"""메모를 읽는 모델과 도구를 쥔 모델 사이에 정해진 칸만 오간다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    y, h = 13.6, 8.0

    def node(x, w, text, color, ec=None, lw=1.4, yy=y):
        d.box(x, yy, w, h, P[color] if color != "bg" else P["bg"], ec=ec, lw=lw)
        d.text(x + w / 2, yy + h / 2, text, size=10.8)

    node(1.5, 14.5, "작업자의 메모", "brown")
    node(21.5, 17, "읽는 모델\n(도구가 없다)", "chip")
    node(44.0, 18, "정해진 칸\n밭, 할 일, 날짜", "bg", ec=P["accent"], lw=2.2)
    node(67.5, 17, "쥔 모델\n(메모를 못 본다)", "chip")
    node(89.5, 9.0, "일정\n등록", "green")
    node(67.5, 17, "민지의 부탁", "gray", yy=1.4)
    for x1, x2, c in ((16.5, 21.0, P["orange"]), (39.0, 43.5, None), (62.5, 67.0, None), (85.0, 89.0, None)):
        d.arrow(x1, y + h / 2, x2, y + h / 2, color=c)
    d.arrow(76, 9.9, 76, 13.1)


diagram("21-two-models", draw, w=10.8, h=2.7, ymax=25)
