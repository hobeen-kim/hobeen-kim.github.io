"""10장 4절 2NF: 부분 함수 종속 컬럼을 학생 테이블로 떼어 내 2NF로 만든다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram


def cell(d, x, y, w, h, s, fc=None, ec=None, lw=1.0, color=None, size=10,
         weight="normal", ls="-", strike=False):
    """표의 칸 하나. (x, y)는 왼쪽 아래 모서리."""
    P = d.P
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor=fc or P["bg"],
                             edgecolor=ec or P["edge"], linewidth=lw,
                             linestyle=ls, zorder=2))
    if s:
        d.text(x + w / 2, y + h / 2, s, size=size, color=color, weight=weight)
    if strike:
        d.ax.plot([x + 0.8, x + w - 0.8], [y + h / 2, y + h / 2],
                  color=P["dim"], lw=1.1, zorder=6)


def grid(d, x, top, cols, widths, rows, rh=3.8, hh=5.6, name=None, tags=None,
         style=None, size=10):
    """표 하나를 그린다.

    top   : 머리칸 윗변의 y
    tags  : {열 번호: "PK" | "FK" | "PK, FK"} 머리칸 둘째 줄에 작게 쓴다
    style : style(i, j) -> dict(fc, ec, lw, color, weight, ls, strike), i=-1은 머리칸
    반환  : (열 경계 x 목록, 행 아래변 y 목록(머리칸 포함))
    """
    P = d.P
    tags = tags or {}
    xs = [x]
    for w in widths:
        xs.append(xs[-1] + w)
    if name:
        d.text(x, top + 1.9, name, size=size + 0.5, weight="bold", ha="left")
    ys = [top - hh]
    for j, c in enumerate(cols):
        tag = tags.get(j)
        fc = P["gray"]
        if tag and "PK" in tag:
            fc = P["blue"]
        elif tag == "FK":
            fc = P["purple"]
        st = {"fc": fc}
        if style:
            st.update(style(-1, j) or {})
        cell(d, xs[j], top - hh, widths[j], hh, None, fc=st.get("fc"),
             ec=st.get("ec"), lw=st.get("lw", 1.0), ls=st.get("ls", "-"))
        cx = (xs[j] + xs[j + 1]) / 2
        if tag:
            d.text(cx, top - hh * 0.36, c, size=size, weight="bold")
            d.text(cx, top - hh * 0.78, tag, size=size - 2.2, color=P["dim"])
        else:
            d.text(cx, top - hh / 2, c, size=size, weight="bold")
    y = top - hh
    for i, r in enumerate(rows):
        y -= rh
        for j, v in enumerate(r):
            st = {}
            if style:
                st.update(style(i, j) or {})
            cell(d, xs[j], y, widths[j], rh, v, size=size, **st)
        ys.append(y)
    return xs, ys


def draw(d):
    P = d.P
    brown = {"fc": P["brown"]}
    green = {"fc": P["green"]}

    def left_style(i, j):
        if i >= 0 and j in (1, 2, 3):
            return brown
        if i >= 0 and j == 5:
            return green
        return None

    rows = [
        ["100", "김철수", "컴퓨터공학", "공학관 301", "CS101", "A"],
        ["100", "김철수", "컴퓨터공학", "공학관 301", "CS201", "B"],
        ["200", "이영희", "전자공학", "공학관 201", "EE101", "A"],
        ["300", "박민수", "컴퓨터공학", "공학관 301", "CS101", "B"],
    ]
    w6 = [7, 7.5, 10, 10.5, 8.5, 6]
    ltop = 34.5
    xs, ys = grid(d, 1.5, ltop, ["학번", "학생명", "학과", "학과사무실", "과목코드", "성적"],
                  w6, rows, name="1NF: 학생수강", tags={0: "PK", 4: "PK"},
                  style=left_style)
    rx = 64.0
    s_top, e_top = 47.0, 23.0
    grid(d, rx, s_top, ["학번", "학생명", "학과", "학과사무실"], [7, 7.5, 10, 10.5],
         [["100", "김철수", "컴퓨터공학", "공학관 301"],
          ["200", "이영희", "전자공학", "공학관 201"],
          ["300", "박민수", "컴퓨터공학", "공학관 301"]],
         name="학생", tags={0: "PK"},
         style=lambda i, j: brown if i >= 0 and j >= 1 else None)
    d.text(rx + 7.0, s_top + 1.9, "학번 → 학생명, 학과, 학과사무실", size=9,
           color=P["dim"], ha="left")
    grid(d, rx, e_top, ["학번", "과목코드", "성적"], [7, 8.5, 6],
         [["100", "CS101", "A"], ["100", "CS201", "B"], ["200", "EE101", "A"],
          ["300", "CS101", "B"]],
         name="수강", tags={0: "PK, FK", 1: "PK"},
         style=lambda i, j: green if i >= 0 and j == 2 else None)
    d.text(rx + 7.0, e_top + 1.9, "(학번, 과목코드) → 성적", size=9,
           color=P["dim"], ha="left")
    ly = (ltop + ys[-1]) / 2
    d.arrow(xs[-1] + 1.5, ly + 2.0, rx - 1.5, s_top - 12.0, color=P["accent"], lw=2.0)
    d.arrow(xs[-1] + 1.5, ly - 2.0, rx - 1.5, e_top - 12.0, color=P["accent"], lw=2.0)


diagram("10-step-2nf", draw, w=12.4, h=6.2, xmax=100, ymax=50)
