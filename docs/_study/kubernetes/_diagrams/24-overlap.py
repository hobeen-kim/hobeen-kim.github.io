"""24장 5절: 매분 도는 93초짜리 잡을 세 정책으로 돌린 시간표 (light/dark PNG).

2026-12-28 12:54:00(UTC)부터 4분. 크론잡과 잡의 이벤트(SuccessfulCreate, SuccessfulDelete, Completed)에서 옮긴 값이다.
"""
from _common import diagram

END = 240
# (이름, [줄마다 [(시작 초, 끝 초, 끝났나)]])
ROWS = [
    ("Allow", [[(0, 93, True), (120, 213, True)], [(60, 153, True), (180, END, None)]]),
    ("Forbid", [[(0, 93, True), (93, 186, True), (186, END, None)]]),
    ("Replace", [[(0, 60, False), (60, 120, False), (120, 180, False), (180, END, None)]]),
]
X0, X1 = 12, 98
H = 4.6


def at(sec):
    return X0 + (X1 - X0) * sec / END


def draw(d):
    P = d.P
    top = 33
    for m in range(5):
        x = at(m * 60)
        d.ax.plot([x, x], [3, top], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)
        d.text(x, top + 2, f"12:5{4 + m}", size=10, color=P["dim"])
    y = top - 6.5
    for name, lanes in ROWS:
        height = len(lanes) * (H + 1)
        d.text(1.5, y - height / 2 + H + 1 - 0.5, name, size=11.5, ha="left")
        for lane in lanes:
            for a, b, done in lane:
                x, w = at(a), at(b) - at(a)
                bad = done is False
                d.box(x + 0.3, y, w - 0.6, H, P["blue"], ec=P["orange"] if bad else None, lw=2.0 if bad else 1.4)
                label = {True: "끝남", False: "지워짐", None: "도는 중"}[done]
                d.text(x + w / 2, y + H / 2, label, size=9.5)
            y -= H + 1
        y -= 2.4


diagram("24-overlap", draw, w=10, h=3.7, ymax=37)
