"""59장 2절: 서버 전체, 데이터베이스, 테이블, 컬럼으로 좁아지는 권한의 범위와 지우가 닿는 칸 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, cell, diagram


def strip(d, x, y, cols, reach):
    """컬럼을 한 줄로 늘어놓는다. reach에 든 컬럼만 파랗게 칠한다."""
    x0 = x
    for name, w in cols:
        on = name in reach
        cell(d, x, y, w, name, d.P["blue" if on else "bg"], color=None if on else d.P["dim"], size=9.5)
        x += w
    lit = sum(w for name, w in cols if name in reach)
    if lit:
        d.ax.add_patch(Rectangle((x0, y), lit, ROW_H, fill=False, edgecolor=d.P["accent"], lw=2.2, zorder=5))


def draw(d):
    P = d.P
    d.box(1, 1, 98, 38, P["chip"])
    d.text(3, 36.4, "서버 전체   *.*", size=10.5, ha="left")
    d.box(3.5, 3, 77, 30.6, P["purple"])
    d.text(5.5, 31.2, "데이터베이스   shop.*", size=10.5, ha="left")

    d.text(7, 27.2, "테이블   shop.orders", size=10, ha="left")
    strip(d, 7, 22.2, [("id", 9), ("member_id", 14), ("ordered_at", 15), ("status", 11)],
          {"id", "member_id", "ordered_at", "status"})
    d.text(7, 18.4, "컬럼   (id, name, region) ON shop.member", size=10, ha="left")
    strip(d, 7, 13.4, [("id", 9), ("name", 12), ("region", 12), ("email", 13), ("joined_on", 14)],
          {"id", "name", "region"})
    d.text(7, 9.6, "staff", size=10, ha="left", color=P["dim"])
    strip(d, 7, 4.6, [("id", 9), ("name", 12), ("dept_id", 12), ("salary", 13), ("…", 7)], set())

    for y, s in ((20.4, "shop_big"), (6.4, "mysql")):
        d.box(83, y, 14, 10, P["bg"])
        d.text(90, y + 5, s, size=10, color=P["dim"])


diagram("59-scope", draw, w=10, h=4.0, xmax=100, ymax=40)
