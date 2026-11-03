"""5장 4절, 9절: JOIN은 행 짝짓기다. 짝 하나가 결과 행 하나가 되고, 짝이 둘인 개발팀은 두 번 나온다 (light/dark PNG)."""
from matplotlib.patches import Circle, Rectangle

from _common import diagram

EMP = [("김철수 · 10", True), ("이영희 · 20", True), ("박민준 · 30", False),
       ("최지아 · NULL", False), ("정다은 · 10", True)]
DEPT = [("10 · 개발팀", True), ("20 · 기획팀", True), ("40 · 운영팀", False)]
EMP_Y = [22.0, 17.5, 13.0, 8.5, 4.0]
DEPT_Y = [22.0, 16.0, 10.0]
# (직원 번호, 부서 번호, 결과 행 번호)
PAIRS = [(0, 0, 1), (1, 1, 2), (4, 0, 3)]
RESULT = [("김철수", "개발팀"), ("이영희", "기획팀"), ("정다은", "개발팀")]


def chip(d, x, y, w, s, on):
    P = d.P
    if on:
        d.box(x, y - 1.6, w, 3.2, P["chip"], ec=P["edge"], lw=1.2)
        d.text(x + w / 2, y, s, size=10)
    else:
        d.ax.add_patch(Rectangle((x, y - 1.6), w, 3.2, facecolor="none",
                                 edgecolor=P["edge"], linestyle="--", lw=1.0,
                                 zorder=2))
        d.text(x + w / 2, y, s, size=10, color=P["dim"])


def badge(d, x, y, n):
    P = d.P
    d.ax.add_patch(Circle((x, y), 1.15, facecolor=P["accent"], edgecolor="none",
                          zorder=6))
    d.ax.text(x, y, str(n), fontsize=8.5, color=P["bg"], ha="center",
              va="center", zorder=7, fontweight="bold")


def draw(d):
    P = d.P
    ex, ew = 3, 17
    dx, dw = 40, 15
    d.text(ex, 26.6, "employees", size=10.5, weight="bold", ha="left")
    d.text(dx, 26.6, "departments", size=10.5, weight="bold", ha="left")
    for (s, on), y in zip(EMP, EMP_Y):
        chip(d, ex, y, ew, s, on)
    for (s, on), y in zip(DEPT, DEPT_Y):
        chip(d, dx, y, dw, s, on)

    for ei, di, n in PAIRS:
        x1, y1 = ex + ew, EMP_Y[ei]
        x2, y2 = dx, DEPT_Y[di]
        d.ax.plot([x1 + 0.3, x2 - 0.3], [y1, y2], color=P["accent"], lw=1.6,
                  zorder=4)
        t = 0.3
        badge(d, x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, n)

    d.text(dx + dw + 1.2, DEPT_Y[0], "짝 2개", size=9.5, color=P["orange"],
           weight="bold", ha="left")

    # 결과 표
    rx = 70
    widths = [11, 11]
    d.text(rx, 26.6, "INNER JOIN 결과", size=10.5, weight="bold", ha="left")
    top = 24.6
    hh = 3.4
    for j, c in enumerate(["emp_name", "dept_name"]):
        x = rx + sum(widths[:j])
        d.ax.add_patch(Rectangle((x, top - hh), widths[j], hh, facecolor=P["gray"],
                                 edgecolor=P["edge"], lw=1.0, zorder=2))
        d.text(x + widths[j] / 2, top - hh / 2, c, size=9.5, weight="bold")
    rh = 3.6
    for i, (name, dept) in enumerate(RESULT):
        y = top - hh - (i + 1) * rh
        for j, v in enumerate((name, dept)):
            x = rx + sum(widths[:j])
            fc = P["bg"]
            if j == 1 and dept == "개발팀":
                fc = P["brown"]
            d.ax.add_patch(Rectangle((x, y), widths[j], rh, facecolor=fc,
                                     edgecolor=P["edge"], lw=1.0, zorder=2))
            d.text(x + widths[j] / 2, y + rh / 2, v, size=10)
        badge(d, rx - 2.2, y + rh / 2, i + 1)
    d.text(rx + sum(widths) + 1.2, top - hh - 2 * rh, "개발팀\n두 번", size=9.5,
           color=P["orange"], weight="bold", ha="left")


diagram("05-row-pairing", draw, w=12.5, h=3.6, xmax=100, ymax=28.8)
