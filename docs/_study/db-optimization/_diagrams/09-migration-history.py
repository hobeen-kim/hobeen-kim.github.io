"""9장: 마이그레이션 파일과 DB별 이력 테이블 (이미 적용한 것은 건너뛰고 남은 것만 실행)."""
from matplotlib.patches import Patch

from _common import diagram

FILES = ["V1__init.sql", "V2__add_users_table.sql",
         "V3__add_email_index.sql", "V4__add_memo_column.sql"]

# (DB 이름, 이미 적용된 버전 수)
DBS = [("로컬 DB", 4), ("스테이징 DB", 3), ("운영 DB", 2)]


def draw(d):
    P = d.P
    # 왼쪽: Git 저장소의 마이그레이션 파일
    d.box(2, 5, 30, 40, P["gray"])
    d.text(17, 41.5, "마이그레이션 파일 (Git 저장소)", size=11.5, weight="bold")
    for i, name in enumerate(FILES):
        y = 33 - i * 7.5
        d.box(4.5, y, 25, 5.2, P["chip"])
        d.text(17, y + 2.6, name, size=10.5)

    # 가운데 화살표
    d.text(39, 44, "flyway migrate", size=10, color=P["dim"])
    ys = [39.5, 24.5, 9.5]
    for y in ys:
        d.arrow(32.5, 25, 45, y, color=P["accent"], rad=0.0)

    # 오른쪽: DB마다 flyway_schema_history
    for row, (db, applied) in enumerate(DBS):
        y0 = 34 - row * 15
        d.box(45, y0, 53, 11, P["blue"])
        d.text(52.5, y0 + 7.2, db, size=11.5, weight="bold")
        d.text(52.5, y0 + 3.2, "flyway_schema_history", size=8.5, color=P["dim"])
        for v in range(4):
            x = 62 + v * 9
            if v < applied:
                d.box(x, y0 + 2.8, 7.6, 5.4, P["green"])
                d.text(x + 3.8, y0 + 5.5, f"V{v + 1}", size=10.5)
            else:
                d.box(x, y0 + 2.8, 7.6, 5.4, P["bg"], ec=P["orange"], lw=2.0)
                d.text(x + 3.8, y0 + 5.5, f"V{v + 1}", size=10.5, color=P["orange"],
                       weight="bold")

    d.legend([Patch(facecolor=P["green"], edgecolor=P["edge"], label="이미 적용됨 (건너뜀)"),
              Patch(facecolor=P["bg"], edgecolor=P["orange"], label="이번 migrate에서 실행")],
             loc="lower right", anchor=(0.995, 0.0), fontsize=9.5)


diagram("09-migration-history", draw, w=12, h=6, xmax=100, ymax=50)
