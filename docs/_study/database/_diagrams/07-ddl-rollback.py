"""7장 5절: 같은 네 문장을 MySQL은 DDL 앞뒤에서 저절로 커밋하고 PostgreSQL은 통째로 되돌리는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

H = 5.0
STEPS = [(11.5, 13, "START\nTRANSACTION"), (27.5, 10, "INSERT"), (50, 12, "ALTER TABLE"), (74.5, 11, "ROLLBACK")]


def lane(d, y, name, spans, result):
    """한 DBMS의 흐름. spans는 트랜잭션이 열려 있는 구간이다."""
    P = d.P
    d.text(0.6, y, name, size=11, ha="left")
    for x1, x2 in spans:
        d.ax.add_patch(Rectangle((x1, y - H / 2 - 1.3), x2 - x1, H + 2.6, facecolor=P["purple"], edgecolor="none", zorder=1))
    d.ax.plot([11.5, 85.5], [y, y], color=P["edge"], lw=1.2, zorder=2)
    for x, w, s in STEPS:
        d.ax.add_patch(Rectangle((x, y - H / 2), w, H, facecolor=P["chip"], edgecolor=P["edge"], lw=1.2, zorder=3))
        d.text(x + w / 2, y, s, size=8.5 if "\n" in s else 9.5)
    d.text(88, y, result, size=10, color=P["accent"], ha="left")


def commit(d, x, y):
    """DDL이 저절로 부른 커밋."""
    P = d.P
    d.ax.text(x, y, "COMMIT", fontsize=9, color=P["orange"], ha="center", va="center", zorder=6,
              bbox=dict(boxstyle="round,pad=0.35", fc=P["bg"], ec=P["orange"], lw=1.4))


def draw(d):
    P = d.P
    my, pg = 18.6, 5.4
    lane(d, my, "MySQL", [(10.2, 43.6)], "행과 컬럼이\n모두 남는다")
    commit(d, 43.6, my)
    commit(d, 68, my)
    d.text(55.8, my + 5.6, "저절로 일어난다", size=9, color=P["orange"])
    d.path([(47.6, my + 5.6), (43.6, my + 5.6), (43.6, my + 1.9)], color=P["orange"], lw=1.2)
    d.path([(64, my + 5.6), (68, my + 5.6), (68, my + 1.9)], color=P["orange"], lw=1.2)
    lane(d, pg, "PostgreSQL", [(10.2, 86.8)], "둘 다 없던\n일이 된다")


diagram("07-ddl-rollback", draw, w=10, h=2.7, xmax=100, ymax=27)
