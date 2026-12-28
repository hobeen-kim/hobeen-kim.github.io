"""10장 4절: 재배 부서를 지울 때 외래 키의 동작에 따라 직원 행이 어떻게 되는지 (light/dark PNG)."""
from _common import ROW_H, badge, diagram, table  # noqa: F401

STAFF = [("준호", "2"), ("도윤", "2"), ("민서", "2"), ("서연", "3")]
GONE = (0, 1, 2)   # 재배 부서의 세 사람


def strike(d, x, y, w):
    d.ax.plot([x + 0.8, x + w - 0.8], [y, y], color=d.P["orange"], lw=1.6, zorder=6)


def draw(d):
    P = d.P
    top = 36.5 + ROW_H
    # 왼쪽: 지우기 전
    ys = table(d, 1, top, "dept (부모)", ("id", "name"), [("2", "재배"), ("3", "배송")], (7, 11), marks={(0, 0): "brown", (0, 1): "brown"})
    d.text(20.2, ys[0], "이 행을 지운다", size=9.5, color=P["orange"], ha="left")
    low = 19.5 + ROW_H
    table(d, 1, low, "staff (자식)", ("name", "dept_id"), STAFF, (9, 9))
    d.ax.plot([36.5, 36.5], [1.5, 41 + ROW_H], color=P["edge"], lw=0.9, ls=(0, (4, 4)))

    panels = [(39, "RESTRICT", "지우지 못한다"), (60, "CASCADE", "함께 지워진다"), (81, "SET NULL", "칸만 비운다")]
    after = {
        "RESTRICT": ([("2", "재배"), ("3", "배송")], STAFF),
        "CASCADE": ([("2", "재배"), ("3", "배송")], STAFF),
        "SET NULL": ([("2", "재배"), ("3", "배송")], [("준호", "NULL"), ("도윤", "NULL"), ("민서", "NULL"), ("서연", "3")]),
    }
    for x, name, note in panels:
        depts, staff = after[name]
        kept = name == "RESTRICT"
        d.text(x + 9, 40.4 + ROW_H, name, size=11.5, weight="bold")
        dys = table(d, x, top, "", ("id", "name"), depts, (7, 11), dim=() if kept else (0,))
        if not kept:
            strike(d, x, dys[0], 18)
        sys_ = table(d, x, low, "", ("name", "dept_id"), staff, (9, 9), dim=GONE if name == "CASCADE" else (),
                     marks={(r, 1): "bg" for r in GONE} if name == "SET NULL" else None)
        if name == "CASCADE":
            for r in GONE:
                strike(d, x, sys_[r], 18)
        d.text(x + 9, 3.0, note, size=10.5, color=P["orange"] if kept else P["dim"])


diagram("10-fk-actions", draw, w=10, h=(43 + ROW_H) / 10, xmax=100, ymax=43 + ROW_H)
