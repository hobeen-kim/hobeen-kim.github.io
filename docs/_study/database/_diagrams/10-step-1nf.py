"""10장 4절 1NF: 한 칸에 여러 값이 든 비정규형을 행으로 나눠 1NF로 만든다 (light/dark PNG)."""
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

    def left_style(i, j):
        if (i, j) == (0, 2):
            return {"fc": P["brown"], "ec": P["orange"], "lw": 2.2,
                    "color": P["orange"], "weight": "bold"}
        return None

    def right_style(i, j):
        if i in (0, 1) and j == 2:
            return {"fc": P["green"], "ec": P["accent"], "lw": 2.0,
                    "weight": "bold"}
        return None

    top = 24.5
    xs, ys = grid(d, 2, top, ["학번", "학생명", "수강과목목록"], [7.5, 8.5, 15],
                  [["100", "김철수", "CS101, CS201"], ["200", "이영희", "EE101"],
                   ["300", "박민수", "CS101"]],
                  name="비정규형", tags={0: "PK"}, style=left_style)
    ymid = top - 5.6 - 3.8 * 1.5
    d.arrow(xs[-1] + 2.0, ymid, xs[-1] + 12.0, ymid, color=P["accent"], lw=2.0)
    d.text(xs[-1] + 7.0, ymid + 2.0, "칸마다 값 하나", size=9.5, color=P["accent"])
    grid(d, xs[-1] + 14.0, top, ["학번", "학생명", "과목코드"], [7.5, 8.5, 10],
         [["100", "김철수", "CS101"], ["100", "김철수", "CS201"],
          ["200", "이영희", "EE101"], ["300", "박민수", "CS101"]],
         name="1NF", tags={0: "PK", 2: "PK"}, style=right_style)


diagram("10-step-1nf", draw, w=9.0, h=3.3, xmax=75, ymax=27.5)
