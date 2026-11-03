"""2장 6절: N:M을 연결 테이블로 푼다. student ← enrollment(student_id, course_id, grade) → course."""
from matplotlib.patches import Rectangle

from _common import diagram


def cell(d, x, y, w, h, fc, ec=None, lw=0.9, z=1.0):
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec or d.P["edge"], lw=lw, zorder=z))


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
            d.text(cx[j] + widths[j] / 2, y + rh / 2, v, size=size)
    return cx


def draw(d):
    P = d.P
    d.text(10.5, 11.4, "student", size=10, weight="bold")
    table(d, 1, 36, [11, 8], ["student_id", "name"],
          [["2024001", "김민준"], ["2024002", "이서연"], ["2024003", "김민준"], ["2024004", "최지우"]])
    d.text(50, 47.6, "enrollment (연결 테이블)", size=10, weight="bold")
    ecx = table(d, 36, 40, [11, 10, 7], ["student_id", "course_id", "grade"],
                [["2024001", "101", "A+"], ["2024001", "102", "B0"], ["2024001", "103", "A0"],
                 ["2024002", "101", "B+"], ["2024003", "101", "A0"], ["2024003", "103", "B+"]])
    d.text(88, 15.8, "course", size=10, weight="bold")
    table(d, 77, 36, [10, 12], ["course_id", "title"],
          [["101", "데이터베이스"], ["102", "운영체제"], ["103", "통계학"]])

    # 외래 키 두 개
    d.arrow((ecx[0] + ecx[1]) / 2, 40.2, 6.5, 36.2, color=P["accent"], lw=1.8, rad=0.3)
    d.text(24, 45.4, "외래 키", size=9.5, color=P["accent"], weight="bold")
    d.arrow((ecx[1] + ecx[2]) / 2, 40.2, 82, 36.2, color=P["accent"], lw=1.8, rad=-0.3)
    d.text(68, 44.8, "외래 키", size=9.5, color=P["accent"], weight="bold")

    # 복합 기본 키
    yb = 40 - 4.4 * 7 - 1.0
    d.ax.plot([ecx[0], ecx[0], ecx[2], ecx[2]], [yb + 0.9, yb, yb, yb + 0.9], color=P["orange"],
              lw=1.6, zorder=3)
    d.text((ecx[0] + ecx[2]) / 2, yb - 2.6, "복합 기본 키 (student_id, course_id)", size=9.2,
           color=P["orange"], weight="bold")


diagram("02-junction-table", draw, w=13, h=6.5, xmax=100, ymax=50)
