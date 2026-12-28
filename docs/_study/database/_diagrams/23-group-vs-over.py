"""23장 1절: GROUP BY는 일곱 행을 부서마다 한 행으로 합치고, OVER는 일곱 행을 남긴 채 평균을 붙인다 (light/dark PNG)."""
from _common import ROW_H, diagram, table

STAFF = [("소라", "1", "430"), ("하은", "1", "350"), ("준호", "2", "380"), ("도윤", "2", "320"),
         ("민서", "2", "320"), ("서연", "3", "360"), ("지우", "3", "300")]
AVG = {"1": "390", "2": "340", "3": "330"}
GROUPS = [(0, 1), (2, 4), (5, 6)]  # 부서마다 첫 행과 끝 행


def draw(d):
    P = d.P
    top = 29.5
    sy = table(d, 37, top, "staff", ("name", "dept_id", "salary"), STAFF, (8, 9, 9))
    gy = table(d, 1, top - 2 * ROW_H, "GROUP BY dept_id", ("dept_id", "dept_avg"), list(AVG.items()), (9, 10))
    oy = table(d, 73, top, "OVER (PARTITION BY dept_id)", ("name", "salary", "dept_avg"),
               [(n, s, AVG[k]) for n, k, s in STAFF], (8, 8, 10))

    for (a, b), y in zip(GROUPS, gy):
        hi, lo = sy[a] + ROW_H * 0.36, sy[b] - ROW_H * 0.36
        d.ax.plot([36.4, 35.6, 35.6, 36.4], [hi, hi, lo, lo], color=P["accent"], lw=1.6, zorder=3)
        d.arrow(35.6, (hi + lo) / 2, 20.4, y, lw=1.6)
    for y1, y2 in zip(sy, oy):
        d.arrow(63.4, y1, 72.6, y2, lw=1.4)


diagram("23-group-vs-over", draw, w=10, h=3.3, xmax=100, ymax=33)
