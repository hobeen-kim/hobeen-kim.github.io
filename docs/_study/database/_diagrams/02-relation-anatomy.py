"""2장 2절: STUDENT 릴레이션 하나에 릴레이션 스키마, 인스턴스, 튜플, 속성, 도메인, 차수, 카디널리티를 표시한다.
옛 글 mermaid(STUDENT 엔터티 student_id, name, major, age)를 실제 표 그림으로 바꿨다(email 컬럼 추가)."""
from matplotlib.patches import Rectangle

from _common import diagram


def cell(d, x, y, w, h, fc, ec=None, lw=0.9, z=1.0):
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec or d.P["edge"], lw=lw, zorder=z))


def table(d, x, ytop, widths, header, rows, rh=4.6, size=9.0):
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


def outline(d, x, y, w, h, color, lw=2.4):
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor="none", edgecolor=color, lw=lw, zorder=4))


def draw(d):
    P = d.P
    ax = d.ax
    rh, ytop = 4.6, 32
    cx = table(d, 22, ytop, [13, 19, 9, 12, 7], ["student_id", "email", "name", "major", "age"],
               [["2024001", "mj.kim@univ.ac.kr", "김민준", "컴퓨터공학", "21"],
                ["2024002", "sy.lee@univ.ac.kr", "이서연", "경영학", "20"],
                ["2024003", "minjun@univ.ac.kr", "김민준", "수학", "23"],
                ["2024004", "jw.choi@univ.ac.kr", "최지우", "컴퓨터공학", "22"]], rh=rh)
    bottom = ytop - rh * 5
    d.text(22, 36, "STUDENT 릴레이션", size=10.5, weight="bold", ha="left")

    # 튜플 (2번째 행)
    outline(d, cx[0], ytop - rh * 3, cx[-1] - cx[0], rh, P["accent"])
    d.text(12, ytop - rh * 2.5, "튜플 (행)", size=10, color=P["accent"], weight="bold")
    d.arrow(16.6, ytop - rh * 2.5, 21.6, ytop - rh * 2.5, color=P["accent"], lw=1.6)

    # 속성 (name 열)
    outline(d, cx[2], bottom, cx[3] - cx[2], ytop - bottom, P["violet"])
    d.text((cx[2] + cx[3]) / 2, 39.2, "속성 (컬럼)", size=10, color=P["violet"], weight="bold")
    d.arrow((cx[2] + cx[3]) / 2, 37.9, (cx[2] + cx[3]) / 2, 32.4, color=P["violet"], lw=1.6)

    # 도메인 (age 열)
    d.text(86, 39.2, "도메인: 15~100의 정수", size=9.5, color=P["orange"], weight="bold")
    d.arrow(80.5, 37.9, (cx[4] + cx[5]) / 2, 32.4, color=P["orange"], lw=1.6)

    # 오른쪽 괄호: 스키마 / 인스턴스
    def vbracket(x, y0, y1, color):
        ax.plot([x - 1.0, x, x, x - 1.0], [y0, y0, y1, y1], color=color, lw=1.5, zorder=3)

    vbracket(84, ytop - rh + 0.2, ytop - 0.2, P["dim"])
    d.text(85.6, ytop - rh / 2, "릴레이션 스키마", size=9.2, ha="left")
    vbracket(84, bottom + 0.2, ytop - rh - 0.2, P["dim"])
    d.text(85.6, (bottom + ytop - rh) / 2 + 1.4, "릴레이션 인스턴스", size=9.2, ha="left")
    d.text(85.6, (bottom + ytop - rh) / 2 - 1.6, "카디널리티 = 4", size=9.2, ha="left",
           color=P["accent"], weight="bold")

    # 아래 괄호: 차수
    ax.plot([cx[0], cx[0], cx[-1], cx[-1]], [bottom - 1.6, bottom - 2.6, bottom - 2.6, bottom - 1.6],
            color=P["dim"], lw=1.5, zorder=3)
    d.text((cx[0] + cx[-1]) / 2, bottom - 5.0, "차수 = 5 (속성 5개)", size=9.6, color=P["violet"],
           weight="bold")


diagram("02-relation-anatomy", draw, w=13, h=5.46, xmax=100, ymax=42)
