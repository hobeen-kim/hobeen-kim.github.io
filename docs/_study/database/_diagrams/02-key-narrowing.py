"""2장 4절: 키를 좁혀 가는 순서. 속성 조합 전체 → 슈퍼 키(유일성) → 후보 키(+최소성) → 기본 키·대체 키,
그리고 다른 테이블의 외래 키가 기본 키를 가리킨다. 옛 글 mermaid(SK → CK → PK/AK, FK -.-> PK)를 그림으로 바꿨다."""
from matplotlib.patches import Rectangle

from _common import diagram


def cell(d, x, y, w, h, fc, ec=None, lw=0.9, z=1.0):
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec or d.P["edge"], lw=lw, zorder=z))


def table(d, x, ytop, widths, header, rows, rh=4.2, size=8.8):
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
    # 겹친 집합
    d.box(2, 2, 62, 46, P["gray"], lw=1.2)
    d.text(4, 45, "속성 조합 전체: 31가지", size=10, weight="bold", ha="left")
    d.text(33, 5.0, "{name}, {major}, {name, major, age} …: 값이 겹칠 수 있어 키가 아니다",
           size=8.4, color=P["dim"])
    d.box(5, 8.5, 56, 33.5, P["blue"], lw=1.2)
    d.text(7, 39.3, "슈퍼 키: 유일성 만족 (24가지)", size=9.8, weight="bold", ha="left")
    d.text(33, 11.6, "{student_id, name}, {email, age}, {student_id, email} …", size=8.4)
    d.box(8, 15, 50, 21.5, P["green"], lw=1.2)
    d.text(10, 33.8, "후보 키: 유일성 + 최소성", size=9.8, weight="bold", ha="left")
    d.box(10.5, 18, 21, 12.5, P["chip"], ec=P["violet"], lw=2.0)
    d.text(21, 24.25, "대체 키\n{email}\n→ UNIQUE 제약", size=9.2)
    d.box(34.5, 18, 21, 12.5, P["chip"], ec=P["accent"], lw=2.4)
    d.text(45, 24.25, "기본 키\n{student_id}\n→ PRIMARY KEY", size=9.2, weight="bold")

    # 다른 테이블의 외래 키
    d.text(83.5, 39.2, "enrollment", size=10, weight="bold")
    cx = table(d, 69, 36, [11, 10, 8], ["student_id", "course_id", "grade"],
               [["2024001", "101", "A+"], ["2024002", "101", "B+"]])
    d.ax.add_patch(Rectangle((cx[0], 36 - 4.2 * 3), 11, 4.2 * 3, facecolor="none",
                             edgecolor=P["accent"], lw=2.2, zorder=4))
    d.text(74.5, 20.0, "외래 키", size=10, color=P["accent"], weight="bold")
    d.arrow(68.8, 29.7, 55.8, 24.25, color=P["accent"], lw=2.0)


diagram("02-key-narrowing", draw, w=13, h=6.5, xmax=100, ymax=50)
