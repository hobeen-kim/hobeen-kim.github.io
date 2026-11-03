"""15장: 같은 조인에서 어느 테이블을 바깥(드라이빙)에 두느냐에 따라 안쪽 찾기 횟수가 달라진다 (light/dark PNG)."""
from _common import diagram


def panel(d, x0, title, outer, outer_fc, inner, inner_fc, loops, loop_color):
    P = d.P
    d.text(x0 + 23.5, 37.5, title, size=10, color=P["dim"])
    d.box(x0 + 1, 18, 19, 13, outer_fc)
    d.text(x0 + 10.5, 27.6, outer[0], size=10.5)
    d.text(x0 + 10.5, 22.4, outer[1], size=9, color=P["dim"])
    d.arrow(x0 + 20.5, 24.5, x0 + 27.5, 24.5, color=loop_color, lw=2.2)
    d.text(x0 + 24, 27.4, "바깥 행마다", size=8.5, color=loop_color)
    d.box(x0 + 28, 18, 19, 13, inner_fc)
    d.text(x0 + 37.5, 27.6, inner[0], size=10.5)
    d.text(x0 + 37.5, 22.4, inner[1], size=9, color=P["dim"])
    d.box(x0 + 9, 6, 29, 6.5, P["chip"], ec=loop_color, lw=1.8)
    d.text(x0 + 23.5, 9.25, loops, size=10.5, color=loop_color)


def draw(d):
    P = d.P
    panel(d, 1, "employees.dept_id 인덱스가 없을 때",
          ("employees", "10만 행 전부"), P["blue"],
          ("departments", "PK로 1행씩"), P["brown"],
          "안쪽 찾기 100,000번", P["orange"])
    d.ax.plot([50, 50], [3, 39], color=P["edge"], lw=1.0, ls="--")
    panel(d, 52, "idx_dept_id를 만든 뒤",
          ("departments", "50행 → 조건 후 1행"), P["brown"],
          ("employees", "idx_dept_id로 2,000행"), P["blue"],
          "안쪽 찾기 1번", P["accent"])


diagram("15-driving-order", draw, w=12, h=4.8, xmax=100, ymax=41)
