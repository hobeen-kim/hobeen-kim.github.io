"""10장 2절 삽입 이상: 수강 신청 전인 신입생 행은 과목코드(기본 키)가 NULL이라 들어가지 못한다 (light/dark PNG)."""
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

COLS = ["학번", "학생명", "학과", "학과사무실", "과목코드", "성적"]
W = [7.5, 8.5, 11, 11.5, 9.5, 6.5]
TAGS = {0: "PK", 4: "PK"}
ROWS = [
    ["100", "김철수", "컴퓨터공학", "공학관 301", "CS101", "A"],
    ["100", "김철수", "컴퓨터공학", "공학관 301", "CS201", "B"],
    ["200", "이영희", "전자공학", "공학관 201", "EE101", "A"],
    ["300", "박민수", "컴퓨터공학", "공학관 301", "CS101", "B"],
]


def draw(d):
    P = d.P
    rows = ROWS + [["400", "최지우", "기계공학", "공학관 101", "NULL", "NULL"]]

    def style(i, j):
        if i == 4:
            if j == 4:
                return {"fc": P["brown"], "ec": P["orange"], "lw": 2.2,
                        "color": P["orange"], "weight": "bold"}
            return {"ls": "--", "color": P["dim"]}
        return None

    xs, ys = grid(d, 2, 29, COLS, W, rows, name="학생수강", tags=TAGS, style=style)
    lx = xs[-1] + 2.0
    y_new = ys[5] + 3.8 / 2
    d.text(lx, y_new + 1.3, "← 넣으려는 행: 수강 신청 전인 신입생", size=10,
           color=P["dim"], ha="left")
    d.text(lx + 2.2, y_new - 1.5, "과목코드(기본 키)가 NULL이라 거부", size=10,
           color=P["orange"], weight="bold", ha="left")
    d.text(lx + 2.2, y_new - 4.3, "ERROR 1048", size=9.5, color=P["orange"],
           ha="left")


diagram("10-insert-anomaly", draw, w=10.5, h=4.125, xmax=84, ymax=33)
