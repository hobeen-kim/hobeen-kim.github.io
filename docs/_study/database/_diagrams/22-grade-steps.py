"""22장 2절: 회원 여섯 행이 spent, graded를 거쳐 등급 셋으로 줄어드는 과정 (light/dark PNG)."""
from _common import ROW_H, diagram, table

SPENT = [("초록영농조합", "721000"), ("햇살농협", "617500"), ("민지네 농장", "433000"),
         ("언덕농원", "180000"), ("바람골농장", "45000"), ("들꽃마을", "0")]
GRADE = ["열매", "열매", "열매", "줄기", "씨앗", "씨앗"]
RESULT = [("열매", "3", "1771500", "88.7"), ("줄기", "1", "180000", "9.0"), ("씨앗", "2", "45000", "2.3")]
GROUPS = [(0, 2), (3, 3), (4, 5)]  # 등급마다 첫 행과 끝 행


def draw(d):
    P = d.P
    top = 26.0
    table(d, 1, top, "1. spent", ("name", "amount"), SPENT, (13, 9))
    gy = table(d, 31, top, "2. graded", ("name", "amount", "grade"),
               [row + (g,) for row, g in zip(SPENT, GRADE)], (13, 9, 7))
    ry = table(d, 68, top, "3. 마지막 SELECT", ("grade", "members", "total", "pct"), RESULT, (7, 9, 9, 6))

    d.arrow(23.6, top - 3.5 * ROW_H, 30.6, top - 3.5 * ROW_H)
    for (a, b), y in zip(GROUPS, ry):
        hi, lo = gy[a] + ROW_H * 0.36, gy[b] - ROW_H * 0.36
        d.ax.plot([60.7, 61.5, 61.5, 60.7], [hi, hi, lo, lo], color=P["accent"], lw=1.6, zorder=3)
        d.arrow(61.5, (hi + lo) / 2, 67.6, y, lw=1.6)


diagram("22-grade-steps", draw, w=10, h=2.95, xmax=100, ymax=29.5)
