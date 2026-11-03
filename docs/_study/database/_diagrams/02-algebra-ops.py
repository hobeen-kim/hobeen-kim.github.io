"""2장 8절 (심화): 관계 대수의 셀렉트(행 고르기), 프로젝트(열 고르기), 조인(행 잇기)을 작은 표로 보인다."""
from matplotlib.patches import Rectangle

from _common import diagram

PW, GAP, RH, FS = 31.3, 2.0, 3.1, 7.6


def cell(d, x, y, w, h, fc, ec=None, lw=0.9, z=1.0):
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec or d.P["edge"], lw=lw, zorder=z))


def table(d, x, ytop, widths, header, rows, rh=RH, size=FS):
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


def outline(d, x, y, w, h, color):
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor="none", edgecolor=color, lw=2.0, zorder=4))


def draw(d):
    P = d.P
    xs = [1, 1 + PW + GAP, 1 + 2 * (PW + GAP)]
    for x in xs:
        d.box(x, 1, PW, 44, P["gray"], lw=1.0)
        d.ax.patches[-1].set_zorder(0.1)

    # 1. 셀렉트
    x0 = xs[0]
    d.text(x0 + PW / 2, 42, r"$\sigma_{age>20}$(STUDENT): 행 고르기", size=10)
    rows = [["2024001", "김민준", "21"], ["2024002", "이서연", "20"], ["2024003", "김민준", "23"],
            ["2024004", "최지우", "22"]]
    tx = x0 + (PW - 22) / 2
    table(d, tx, 38, [9.5, 7, 5.5], ["student_id", "name", "age"], rows)
    for i in (0, 2, 3):
        outline(d, tx, 38 - RH * (i + 2), 22, RH, P["accent"])
    d.arrow(x0 + PW / 2, 22.0, x0 + PW / 2, 19.2)
    table(d, tx, 18.7, [9.5, 7, 5.5], ["student_id", "name", "age"], [rows[0], rows[2], rows[3]])

    # 2. 프로젝트
    x0 = xs[1]
    d.text(x0 + PW / 2, 42, r"$\pi_{name,\ major}$(STUDENT): 열 고르기", size=10)
    rows2 = [["2024001", "김민준", "컴퓨터공학"], ["2024002", "이서연", "경영학"],
             ["2024003", "김민준", "수학"], ["2024004", "최지우", "컴퓨터공학"]]
    tx = x0 + (PW - 25) / 2
    cx = table(d, tx, 38, [9.5, 7, 8.5], ["student_id", "name", "major"], rows2)
    outline(d, cx[1], 38 - RH * 5, cx[3] - cx[1], RH * 5, P["violet"])
    d.arrow(x0 + PW / 2, 22.0, x0 + PW / 2, 19.2)
    table(d, x0 + (PW - 15.5) / 2, 18.7, [7, 8.5], ["name", "major"], [r[1:] for r in rows2])

    # 3. 조인
    x0 = xs[2]
    d.text(x0 + PW / 2, 42, r"STUDENT $\bowtie$ ENROLLMENT: 행 잇기", size=10)
    table(d, x0 + 1.6, 38, [8.4, 5.6], ["student_id", "name"], [["2024002", "이서연"], ["2024003", "김민준"]])
    table(d, x0 + 16.2, 38, [8.4, 5.6], ["student_id", "course_id"],
          [["2024002", "101"], ["2024003", "101"], ["2024003", "103"]])
    d.arrow(x0 + PW / 2, 24.8, x0 + PW / 2, 21.8)
    table(d, x0 + (PW - 21) / 2, 21.3, [8.4, 6, 6.6], ["student_id", "name", "course_id"],
          [["2024002", "이서연", "101"], ["2024003", "김민준", "101"], ["2024003", "김민준", "103"]])


diagram("02-algebra-ops", draw, w=14, h=6.44, xmax=100, ymax=46)
