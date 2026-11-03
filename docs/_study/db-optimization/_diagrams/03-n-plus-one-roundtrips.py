"""3장 2절 N+1 왕복: 글 목록 1번 + 작성자 조회 10번 = 11번 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    app_x, db_x = 20, 80
    # 머리
    d.box(app_x - 11, 52, 22, 6.5, P["blue"])
    d.text(app_x, 55.25, "애플리케이션", size=10.5, weight="bold")
    d.box(db_x - 11, 52, 22, 6.5, P["gray"])
    d.text(db_x, 55.25, "DB", size=10.5, weight="bold")
    for x in (app_x, db_x):
        d.ax.plot([x, x], [52, 4], color=P["edge"], lw=1.2, ls=(0, (4, 3)), zorder=1)

    def trip(y, req, resp, color):
        d.arrow(app_x + 0.5, y, db_x - 0.5, y, color=color, lw=1.6)
        d.text(50, y + 1.5, req, size=8.8)
        d.arrow(db_x - 0.5, y - 3.2, app_x + 0.5, y - 3.2, color=P["dim"], lw=1.1, ls="--")
        d.text(50, y - 1.8, resp, size=8.2, color=P["dim"])

    trip(48, "select ... from posts", "글 10개 (author_id만)", P["accent"])
    ys = [40, 33, 26]
    for i, y in enumerate(ys, start=1):
        trip(y, f"select ... from members where id = ?   (id = {i})", "회원 1명", P["orange"])
    d.text(50, 18.5, "⋮   (id = 4 ~ 9)", size=10, color=P["dim"])
    trip(13, "select ... from members where id = ?   (id = 10)", "회원 1명", P["orange"])

    # 왼쪽 묶음 표시
    d.ax.plot([6, 4.5, 4.5, 6], [48.3, 48.3, 44.6, 44.6], color=P["accent"], lw=1.4)
    d.text(3.5, 46.4, "1번", size=9.4, color=P["accent"], ha="right", weight="bold")
    d.ax.plot([6, 4.5, 4.5, 6], [40.3, 40.3, 9.6, 9.6], color=P["orange"], lw=1.4)
    d.text(3.5, 25, "10번", size=9.4, color=P["orange"], ha="right", weight="bold")
    d.box(30, 1.2, 40, 5, P["chip"], ec=P["orange"], lw=1.4)
    d.text(50, 3.7, "왕복 1 + 10 = 11번", size=10, weight="bold", color=P["orange"])


diagram("03-n-plus-one-roundtrips", draw, w=12, h=7.2, xmax=100, ymax=60)
