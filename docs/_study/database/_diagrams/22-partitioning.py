"""22장 2절: 수평 파티셔닝(연도별로 행을 나눔)과 수직 파티셔닝(컬럼을 나눔)."""
from _common import diagram


def group(d, x, y, w, h, title):
    P = d.P
    d.box(x, y, w, h, P["gray"], lw=1.0)
    d.ax.patches[-1].set_zorder(0.1)
    d.text(x + 1.5, y + h - 2.6, title, size=10.5, weight="bold", ha="left")


def cells(d, x, y, widths, labels, fcs, h=3.4, size=7.8, ec=None):
    for w, label, fc in zip(widths, labels, fcs):
        d.box(x, y, w - 0.25, h, fc, ec=ec, lw=1.0, r=0.01)
        d.text(x + (w - 0.25) / 2, y + h / 2, label, size=size)
        x += w


def draw(d):
    P = d.P
    year_fc = {"2022": P["brown"], "2023": P["blue"], "2024": P["green"], "2025": P["purple"]}
    rows = [("1", "2022-03-15"), ("2", "2022-11-02"), ("3", "2023-05-20"),
            ("4", "2024-01-07"), ("5", "2024-08-30"), ("6", "2025-02-14")]

    # 수평 파티셔닝
    group(d, 1, 1, 57, 45, "수평 파티셔닝 (RANGE, 연도별)")
    d.text(14.5, 38.0, "orders: 애플리케이션에는 테이블 하나", size=8.4, color=P["dim"])
    cells(d, 4, 32.5, (7, 14), ("order_id", "order_date"), (P["chip"], P["chip"]), ec=P["edge"])
    y = 28.7
    for oid, date in rows:
        fc = year_fc[date[:4]]
        cells(d, 4, y, (7, 14), (oid, date), (fc, fc))
        y -= 3.8
    d.arrow(25.6, 21, 30.6, 21, lw=2.0)

    parts = [("p2022", [rows[0], rows[1]]), ("p2023", [rows[2]]),
             ("p2024", [rows[3], rows[4]]), ("p_future", [rows[5]])]
    y_top = 37.0
    for name, prs in parts:
        h = 1.6 + 3.8 * len(prs)
        d.box(31.0, y_top - h, 25.5, h, P["chip"], ec=P["accent"], lw=1.3)
        d.text(32.6, y_top - h / 2, name, size=8.6, ha="left", weight="bold")
        yy = y_top - 0.8 - 3.2
        for oid, date in prs:
            fc = year_fc[date[:4]]
            cells(d, 40.8, yy, (3.5, 10.5), (oid, date), (fc, fc), h=3.2, size=7.6)
            yy -= 3.8
        y_top -= h + 1.0

    # 수직 파티셔닝
    group(d, 60, 1, 39, 45, "수직 파티셔닝")
    d.text(79.5, 38.0, "원래 users: 큰 컬럼이 함께 있다", size=8.4, color=P["dim"])
    cells(d, 62, 32.5, (4, 6, 7, 11, 6), ("id", "name", "email", "profile_image", "bio"),
          (P["blue"], P["blue"], P["blue"], P["brown"], P["brown"]), ec=P["edge"])
    d.text(70.5, 30.0, "자주 읽는다", size=7.8, color=P["dim"])
    d.text(87.5, 30.0, "크고 드물게 읽는다", size=7.8, color=P["dim"])
    d.arrow(69.2, 28.0, 69.2, 20.8, lw=1.8)
    d.arrow(87.5, 28.0, 87.7, 20.8, lw=1.8)

    d.text(69.2, 19.4, "users", size=8.6, weight="bold")
    cells(d, 61.5, 14.5, (3.5, 5.5, 6.5), ("id", "name", "email"), (P["blue"],) * 3, ec=P["edge"])
    d.text(87.7, 19.4, "users_detail", size=8.6, weight="bold")
    cells(d, 78.5, 14.5, (5.5, 9.2, 3.8), ("user_id", "profile_image", "bio"),
          (P["blue"], P["brown"], P["brown"]), ec=P["edge"])
    d.ax.plot([63.1, 63.1, 81.1, 81.1], [14.2, 10.5, 10.5, 14.2], color=P["violet"], lw=1.3)
    d.text(72.1, 7.6, "1:1, id = user_id로 조인", size=8.2, color=P["violet"])
    d.text(80.0, 3.6, "DBMS 기능이 아니라 테이블을 둘로 나누는 설계", size=7.8, color=P["dim"])


diagram("22-partitioning", draw, w=12, h=5.4, xmax=100, ymax=47)
