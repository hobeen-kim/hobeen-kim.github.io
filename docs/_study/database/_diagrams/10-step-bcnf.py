"""10장 4절 BCNF: 후보 키가 아닌 결정자(교수)를 기준으로 수강교수 테이블을 나눈다 (light/dark PNG)."""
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

    def left_style(i, j):
        if i in (0, 1) and j in (1, 2):
            return {"fc": P["brown"], "ec": P["orange"], "lw": 2.0,
                    "color": P["orange"], "weight": "bold"}
        return None

    top = 23.0
    xs, ys = grid(d, 1.5, top, ["학번", "과목명", "교수"], [7, 12, 8.5],
                  [["100", "데이터베이스", "김교수"], ["200", "데이터베이스", "김교수"],
                   ["100", "알고리즘", "이교수"], ["300", "데이터베이스", "박교수"]],
                  name="수강교수", tags={0: "PK", 1: "PK"}, style=left_style)
    curved(d, (xs[2] + xs[3]) / 2, (xs[1] + xs[2]) / 2, top, 3.2,
           P["violet"], "교수 → 과목명")
    ymid = (top + ys[-1]) / 2
    d.arrow(xs[-1] + 2.0, ymid, xs[-1] + 11.0, ymid, color=P["accent"], lw=2.0)
    d.text(xs[-1] + 6.5, ymid + 2.0, "분해", size=9.5, color=P["accent"])
    rx = xs[-1] + 13.0
    xs2, _ = grid(d, rx, top, ["학번", "교수"], [7, 8.5],
                  [["100", "김교수"], ["200", "김교수"], ["100", "이교수"],
                   ["300", "박교수"]],
                  name="학생교수", tags={0: "PK", 1: "PK, FK"})
    grid(d, xs2[-1] + 4.0, top, ["교수", "과목명"], [8.5, 12],
         [["김교수", "데이터베이스"], ["이교수", "알고리즘"], ["박교수", "데이터베이스"]],
         name="교수과목", tags={0: "PK"})


diagram("10-step-bcnf", draw, w=9.66, h=3.39, xmax=84, ymax=29.5)
