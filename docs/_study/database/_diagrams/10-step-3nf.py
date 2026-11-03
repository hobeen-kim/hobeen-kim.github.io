"""10장 4절 3NF: 이행 함수 종속(학과 -> 학과사무실)을 학과 테이블로 떼어 내 3NF로 만든다 (light/dark PNG)."""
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


def curved(d, x1, x2, y, h, color, label):
    """머리칸 위에서 x1 컬럼 -> x2 컬럼으로 넘어가는 종속 화살표."""
    d.ax.plot([x1, x1, x2], [y, y + h, y + h], color=color, lw=1.8, zorder=4)
    d.arrow(x2, y + h, x2, y + 0.2, color=color, lw=1.8)
    d.text((x1 + x2) / 2, y + h + 1.4, label, size=9.5, color=color,
           weight="bold")


def draw(d):
    P = d.P
    brown = {"fc": P["brown"]}

    def left_style(i, j):
        if i >= 0 and j == 3:
            st = {"fc": P["brown"]}
            if i in (0, 2):
                st.update(ec=P["orange"], lw=2.0, color=P["orange"],
                          weight="bold")
            return st
        return None

    top = 20.0
    w4 = [7, 7.5, 10, 10.5]
    xs, ys = grid(d, 1.5, top, ["학번", "학생명", "학과", "학과사무실"], w4,
                  [["100", "김철수", "컴퓨터공학", "공학관 301"],
                   ["200", "이영희", "전자공학", "공학관 201"],
                   ["300", "박민수", "컴퓨터공학", "공학관 301"]],
                  name="2NF: 학생", tags={0: "PK"}, style=left_style)
    curved(d, (xs[2] + xs[3]) / 2, (xs[3] + xs[4]) / 2, top, 3.2,
           P["violet"], "학과 → 학과사무실")
    ymid = (top + ys[-1]) / 2
    d.arrow(xs[-1] + 2.0, ymid, xs[-1] + 11.0, ymid, color=P["accent"], lw=2.0)
    d.text(xs[-1] + 6.5, ymid + 2.0, "분해", size=9.5, color=P["accent"])
    rx = xs[-1] + 13.0
    xs2, _ = grid(d, rx, top, ["학번", "학생명", "학과"], [7, 7.5, 10],
                  [["100", "김철수", "컴퓨터공학"], ["200", "이영희", "전자공학"],
                   ["300", "박민수", "컴퓨터공학"]],
                  name="학생", tags={0: "PK", 2: "FK"})
    grid(d, xs2[-1] + 4.0, top, ["학과", "학과사무실"], [10, 10.5],
         [["컴퓨터공학", "공학관 301"], ["전자공학", "공학관 201"]],
         name="학과", tags={0: "PK"},
         style=lambda i, j: brown if i >= 0 and j == 1 else None)


diagram("10-step-3nf", draw, w=11.8, h=3.13, xmax=100, ymax=26.5)
