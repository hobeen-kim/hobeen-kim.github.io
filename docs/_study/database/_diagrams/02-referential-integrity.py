"""2장 5절: 참조 무결성. employee.dept_id(외래 키)가 department.dept_id(기본 키)를 가리키고,
없는 부서(99)를 넣거나 참조 중인 부서(10)를 지우면 거부된다. NULL은 허용."""
from matplotlib.patches import Rectangle

from _common import diagram


def cell(d, x, y, w, h, fc, ec=None, lw=0.9, z=1.0, ls="-"):
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec or d.P["edge"], lw=lw,
                             zorder=z, linestyle=ls))


def table(d, x, ytop, widths, header, rows, rh=4.4, size=9.0):
    P = d.P
    cx = [x]
    for w in widths:
        cx.append(cx[-1] + w)
    for j, h in enumerate(header):
        cell(d, cx[j], ytop - rh, widths[j], rh, P["blue"])
        d.text(cx[j] + widths[j] / 2, ytop - rh / 2, h, size=size, weight="bold")
    for i, row in enumerate(rows):
        y = ytop - rh * (i + 2)
        for j, v in enumerate(row):
            cell(d, cx[j], y, widths[j], rh, P["chip"])
            d.text(cx[j] + widths[j] / 2, y + rh / 2, v, size=size,
                   color=P["dim"] if v == "NULL" else None)
    return cx


def xmark(d, x, y, s, color):
    d.ax.plot([x - s, x + s], [y - s, y + s], color=color, lw=2.4, zorder=6)
    d.ax.plot([x - s, x + s], [y + s, y - s], color=color, lw=2.4, zorder=6)


def draw(d):
    P = d.P
    rh, top = 4.4, 41
    d.text(19, 44.6, "employee (자식 테이블)", size=10, weight="bold")
    ecx = table(d, 4, top, [9, 11, 10], ["emp_id", "name", "dept_id"],
                [["1", "한도윤", "10"], ["2", "윤서아", "10"], ["3", "오지훈", "20"],
                 ["4", "신유나", "NULL"]], rh=rh)
    d.text(77, 44.6, "department (부모 테이블)", size=10, weight="bold")
    table(d, 66, top, [10, 12], ["dept_id", "dept_name"], [["10", "개발팀"], ["20", "영업팀"]], rh=rh)

    # 외래 키 → 기본 키
    row_mid = [top - rh * (i + 1.5) for i in range(4)]
    d.arrow(ecx[3], row_mid[0], 66, row_mid[0], lw=1.6)
    d.arrow(ecx[3], row_mid[1], 66, row_mid[0] - 0.6, lw=1.6)
    d.arrow(ecx[3], row_mid[2], 66, row_mid[1], lw=1.6)
    d.text(50, 39.6, "dept_id (외래 키) → dept_id (기본 키)", size=8.6, color=P["dim"])
    d.text(35.5, row_mid[3], "NULL: 아직 부서 없음 (허용)", size=8.6, color=P["dim"], ha="left")

    # 거부 1: 없는 부서 99를 가리키는 새 행
    d.text(19, 14.6, "새로 넣으려는 행", size=8.8, color=P["orange"], weight="bold")
    x = 4
    for w, v in zip([9, 11, 10], ["5", "강태오", "99"]):
        cell(d, x, 7.6, w, rh, P["chip"], ec=P["orange"], lw=1.6, ls="--")
        d.text(x + w / 2, 7.6 + rh / 2, v, size=9.0)
        x += w
    d.arrow(34.4, 9.8, 61.5, 21.0, color=P["orange"], lw=1.6, ls="--")
    xmark(d, 63.4, 22.0, 1.1, P["orange"])
    d.text(66, 17.6, "부서 99가 없어 거부", size=9, color=P["orange"], weight="bold", ha="left")

    # 거부 2: 참조 중인 부서 10 삭제
    cell(d, 66, top - rh * 2, 22, rh, "none", ec=P["orange"], lw=2.0, z=4, ls="--")
    d.text(77, top - rh * 3 - 2.4, "행 10 삭제: 참조 중이라 거부", size=9, color=P["orange"],
           weight="bold")


diagram("02-referential-integrity", draw, w=13, h=6.24, xmax=100, ymax=48)
