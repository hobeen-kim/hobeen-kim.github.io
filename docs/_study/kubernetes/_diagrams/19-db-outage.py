"""19장 6절: 데이터베이스가 4분 멈춘 동안 세 앱의 /fields가 답한 때 (light/dark PNG). 값은 실습에서 1초마다 불러 얻은 것이다."""
from matplotlib.patches import Rectangle

from _common import diagram

X = lambda t: 27 + t * 0.215            # 데이터베이스를 끈 때부터의 초를 가로 자리로
OFF, ON, END = 0, 242, 325
# 답하지 못한 때(초)
ROWS = [
    ("liveness로 묻는 앱", "다시 시작 6번", [(29, 30), (59, 60), (89, 90), (119, 120), (149, 201), (230, 231.5)]),
    ("readiness로 묻는 앱", "다시 시작 0번", [(11, 246)]),
    ("묻지 않는 앱", "다시 시작 0번", []),
]


def draw(d):
    P = d.P
    d.text(12, 38.6, "데이터베이스", size=11)
    d.box(X(OFF), 36.4, X(ON) - X(OFF), 4.4, P["bg"], ec=P["orange"])
    d.text((X(OFF) + X(ON)) / 2, 38.6, "멈춤 (4분)", size=10, color=P["orange"])
    d.box(X(ON), 36.4, X(END) - X(ON), 4.4, P["brown"])
    d.text((X(ON) + X(END)) / 2, 38.6, "돌아옴", size=10)
    for i, (name, sub, down) in enumerate(ROWS):
        y = 26 - i * 9.5
        d.text(12, y + 3.7, name, size=11)
        d.text(12, y + 1, sub, size=9, color=P["dim"])
        d.box(X(OFF), y, X(END) - X(OFF), 5, P["blue"])
        for a, b in down:
            w = max(X(b) - X(a), 0.5)
            d.ax.add_patch(Rectangle((X(a), y - 0.05), w, 5.1, facecolor=P["orange"], edgecolor="none", zorder=3))
    for t in (0, 60, 120, 180, 240, 300):
        d.text(X(t), 2.2, f"{t // 60}분", size=9.5, color=P["dim"])
    d.arrow(X(0), 4.6, X(END) + 1.5, 4.6, color=P["dim"], lw=1.3)


diagram("19-db-outage", draw, w=11, h=4.3, ymax=42.5)
