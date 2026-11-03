"""4장: WHERE dept_id <> 1을 평가할 때 행마다 TRUE, FALSE, UNKNOWN이 되고 TRUE만 남는 모습."""
from _common import diagram

ROWS = [
    ("김민준", "1", "1 <> 1", "FALSE"),
    ("이서연", "1", "1 <> 1", "FALSE"),
    ("박지훈", "2", "2 <> 1", "TRUE"),
    ("최유진", "2", "2 <> 1", "TRUE"),
    ("강이슬", "3", "3 <> 1", "TRUE"),
    ("한지민", "NULL", "NULL <> 1", "UNKNOWN"),
]


def draw(d):
    P = d.P
    heads = [(13, "행 (dept_id)"), (39, "조건 dept_id <> 1"), (63, "결과"), (86, "WHERE 판정")]
    for x, s in heads:
        d.text(x, 49, s, size=10, color=P["dim"])
    for i, (name, dept, expr, res) in enumerate(ROWS):
        y = 40 - i * 7
        d.box(3, y, 20, 5, P["chip"], lw=1.0)
        d.text(13, y + 2.5, f"{name} ({dept})", size=9.6)
        d.arrow(23.4, y + 2.5, 28.6, y + 2.5, lw=1.2, color=P["edge"])
        d.box(29, y, 20, 5, P["gray"], lw=1.0)
        d.text(39, y + 2.5, expr, size=9.6)
        d.arrow(49.4, y + 2.5, 55.6, y + 2.5, lw=1.2, color=P["edge"])
        color = {"TRUE": "green", "FALSE": "gray", "UNKNOWN": "brown"}[res]
        d.box(56, y, 14, 5, P[color], lw=1.6 if res == "UNKNOWN" else 1.0,
              ec=P["orange"] if res == "UNKNOWN" else None)
        d.text(63, y + 2.5, res, size=9.6, weight="bold")
        d.arrow(70.4, y + 2.5, 77.6, y + 2.5, lw=1.2, color=P["edge"])
        keep = res == "TRUE"
        d.box(78, y, 16, 5, P["green"] if keep else P["chip"], lw=1.0)
        d.text(86, y + 2.5, "결과에 남음" if keep else "버림", size=9.6,
               color=P["text"] if keep else P["dim"])


diagram("04-where-unknown", draw, w=12, h=6.36, xmax=100, ymax=53)
