"""7장 1절: DDL은 테이블의 틀에, DML은 행에 닿고, DCL은 길목을, TCL은 확정과 취소를 맡는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram, table

DEPT = [("1", "운영"), ("2", "재배"), ("3", "배송"), ("4", "기획")]
BOX_H = 6.2


def branch(d, x, cy, w, name, verbs):
    """갈래 하나. 이름과 문장을 두 줄로 적는다. cy는 상자의 가운데다."""
    d.box(x, cy - BOX_H / 2, w, BOX_H, d.P["chip"])
    d.text(x + w / 2, cy + 1.25, name, size=11, weight="bold")
    d.text(x + w / 2, cy - 1.45, verbs, size=9.5, color=d.P["dim"])


def draw(d):
    P = d.P
    top, tx = 24.6, 43.5
    ys = table(d, tx, top, "dept", ("id", "name"), DEPT, (7, 11))
    end = tx + 18

    # DDL은 머리칸(틀)으로 간다
    head_y = top - 1.75
    branch(d, 3, head_y, 27, "DDL: 틀", "CREATE  ALTER  DROP")
    d.arrow(30.6, head_y, tx - 0.4, head_y)

    # DML은 행으로 간다. 세로줄이 행 넷을 묶는다
    dml_y = ys[1] - 1.6
    d.ax.plot([tx - 1.3, tx - 1.3], [ys[-1] - 1.4, ys[0] + 1.4], color=P["accent"], lw=1.8, zorder=4)
    branch(d, 3, dml_y, 27, "DML: 행", "INSERT  SELECT  UPDATE  DELETE")
    d.arrow(30.6, dml_y, tx - 1.4, dml_y)

    # TCL은 DML이 한 일의 묶음을 둘러싼다
    d.ax.add_patch(Rectangle((1, dml_y - 10.4), 31, 14.6, facecolor="none", edgecolor=P["edge"],
                             lw=1.2, ls=(0, (4, 3)), zorder=1))
    d.text(16.5, dml_y - 5.6, "TCL: 확정과 취소", size=11, weight="bold")
    d.text(16.5, dml_y - 8.3, "COMMIT  ROLLBACK", size=9.5, color=P["dim"])

    # DCL은 테이블로 가는 길목을 지킨다
    d.box(84.5, dml_y - BOX_H / 2, 14, BOX_H, P["gray"])
    d.text(91.5, dml_y, "배송 담당", size=10.5)
    d.arrow(84.2, dml_y, 81.2, dml_y)
    branch(d, 66, dml_y, 14.8, "DCL: 권한", "GRANT  REVOKE")
    d.arrow(65.7, dml_y, end + 0.4, dml_y)


diagram("07-sql-branches", draw, w=10, h=2.75, xmax=100, ymax=27.5)
