"""5장 6절: LEFT JOIN에서 조건을 ON에 둘 때와 WHERE에 둘 때 (light/dark PNG).

위: ON 단계에서 개발팀만 짝지으므로 직원 5명이 모두 남는다.
아래: JOIN이 끝난 뒤 WHERE가 걸러서 개발팀 직원 2명만 남는다.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from _common import diagram

MONO = "Menlo"


def mono():
    """Menlo에 없는 한글은 _common이 정한 한글 글꼴로 대신 그린다."""
    return [MONO] + list(plt.rcParams["font.family"])


def table(d, x, top, rows, style=None, widths=(9.5, 9.5), hh=3.0, rh=3.0):
    """emp_name | dept_name 표. style(i) -> dict(fc, color, strike)."""
    P = d.P
    xs = [x, x + widths[0], x + widths[0] + widths[1]]
    for j, c in enumerate(["emp_name", "dept_name"]):
        d.ax.add_patch(Rectangle((xs[j], top - hh), widths[j], hh, facecolor=P["gray"],
                                 edgecolor=P["edge"], lw=1.0, zorder=2))
        d.text((xs[j] + xs[j + 1]) / 2, top - hh / 2, c, size=9, weight="bold")
    y = top - hh
    for i, r in enumerate(rows):
        y -= rh
        st = (style(i) if style else None) or {}
        for j, v in enumerate(r):
            fc = st.get("fc", P["bg"])
            if v == "NULL" and not st.get("strike"):
                color = P["dim"]
            else:
                color = st.get("color")
            d.ax.add_patch(Rectangle((xs[j], y), widths[j], rh, facecolor=fc,
                                     edgecolor=P["edge"], lw=1.0, zorder=2))
            d.text((xs[j] + xs[j + 1]) / 2, y + rh / 2, v, size=9.5, color=color)
        if st.get("strike"):
            d.ax.plot([xs[0] + 0.8, xs[2] - 0.8], [y + rh / 2, y + rh / 2],
                      color=P["orange"], lw=1.4, zorder=6)
    return y


def cond_box(d, x, top, w, h, title, code):
    P = d.P
    d.box(x, top - h, w, h, P["chip"], ec=P["edge"], lw=1.2)
    d.text(x + 1.2, top - 1.9, title, size=10, weight="bold", ha="left",
           color=P["accent"])
    d.ax.text(x + 1.2, top - 4.2, code, fontsize=8.2, family=mono(), color=P["text"],
              ha="left", va="top", zorder=5, linespacing=1.5)


def band(d, top, title, code, joined, where, result, strike_rows):
    P = d.P
    cond_box(d, 1.5, top, 25.5, 9.6, title, code)

    d.text(31, top + 1.8, "1. JOIN (ON으로 짝짓기)", size=9.5, ha="left",
           color=P["dim"])

    def st1(i):
        if i in strike_rows:
            return {"strike": True, "color": P["dim"]}
        return None

    table(d, 31, top, joined, st1)
    d.arrow(50.5, top - 9.0, 54.5, top - 9.0, color=P["edge"], lw=1.4)

    d.text(55.5, top + 1.8, "2. WHERE (거르기)", size=9.5, ha="left",
           color=P["dim"])
    if where:
        d.box(55.5, top - 13.5, 15.5, 9.0, P["brown"], ec=P["orange"], lw=1.4)
        d.ax.text(63.25, top - 9.0, where, fontsize=8.2, family=mono(),
                  color=P["text"], ha="center", va="center", zorder=5,
                  linespacing=1.5)
    else:
        d.ax.add_patch(Rectangle((55.5, top - 13.5), 15.5, 9.0, facecolor="none",
                                 edgecolor=P["edge"], linestyle="--", lw=1.0,
                                 zorder=2))
        d.text(63.25, top - 9.0, "WHERE 없음", size=9.5, color=P["dim"])
    d.arrow(72.0, top - 9.0, 76.0, top - 9.0, color=P["edge"], lw=1.4)

    d.text(77, top + 1.8, f"결과 {len(result)}행", size=9.5, ha="left",
           weight="bold", color=P["accent"])

    def st2(i):
        if result[i][1] == "개발팀":
            return {"fc": P["blue"]}
        return None

    table(d, 77, top, result, st2)


def draw(d):
    on_join = [("김철수", "개발팀"), ("이영희", "NULL"), ("박민준", "NULL"),
               ("최지아", "NULL"), ("정다은", "개발팀")]
    plain_join = [("김철수", "개발팀"), ("이영희", "기획팀"), ("박민준", "NULL"),
                  ("최지아", "NULL"), ("정다은", "개발팀")]
    band(d, 45.0, "조건을 ON에",
         "LEFT JOIN departments d\n  ON e.dept_id = d.dept_id\n AND d.dept_name = '개발팀'",
         on_join, None, on_join, ())
    band(d, 21.0, "조건을 WHERE에",
         "LEFT JOIN departments d\n  ON e.dept_id = d.dept_id\nWHERE d.dept_name = '개발팀'",
         plain_join, "d.dept_name\n= '개발팀'",
         [("김철수", "개발팀"), ("정다은", "개발팀")], (1, 2, 3))


diagram("05-on-vs-where", draw, w=12.5, h=6.25, xmax=100, ymax=50)
