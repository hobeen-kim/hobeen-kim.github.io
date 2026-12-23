"""CH26 1절 네 가지 탐지 방법이 나서는 때 (light/dark PNG)."""
from _common import diagram

STAGES = [(4, "파일이 들어온다"), (37, "실행된다"), (70, "흔적이 남는다")]
W = 26


def draw(d):
    P = d.P
    for i, (x, name) in enumerate(STAGES):
        d.box(x, 31.5, W, 6.5, P["gray"])
        d.text(x + W / 2, 34.75, name, size=12)
        if i:
            d.arrow(STAGES[i - 1][0] + W + 0.6, 34.75, x - 0.6, 34.75, color=P["edge"])

    def method(x, w, name, line):
        d.box(x, 18, w, 9, P["blue"], ec=P["accent"], lw=2.0)
        d.text(x + w / 2, 24.4, name, size=11.5)
        d.text(x + w / 2, 20.6, line, size=9.5)

    method(1.5, 15, "시그니처", "알려진 조각인가")
    method(18, 15, "휴리스틱", "얼마나 수상한가")
    method(37, W, "행위 기반", "무슨 일을 하고 있나")
    method(70, W, "무결성 검사", "처음과 달라졌나")

    d.ax.fill([4, 96, 96], [7, 7, 13], color=P["brown"], zorder=2, lw=0)
    d.ax.plot([4, 96], [7, 13], color=P["orange"], lw=1.6, zorder=3)
    d.text(50, 3.8, "알아챘을 때까지 벌어진 피해", size=10.5, color=P["dim"])


diagram("26-detect-when", draw, w=10.5, h=4.4, ymax=41)
