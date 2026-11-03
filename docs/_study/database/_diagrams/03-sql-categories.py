"""3장: SQL 명령의 네 갈래(DDL, DML, DCL, TCL)와 대표 명령."""
from _common import diagram


GROUPS = [
    ("DDL", "테이블 구조 (설계도)", "blue", ["CREATE", "ALTER", "DROP", "TRUNCATE"]),
    ("DML", "행 데이터 (가구 넣고 빼기)", "green", ["SELECT", "INSERT", "UPDATE", "DELETE"]),
    ("DCL", "권한 (출입 카드)", "brown", ["GRANT", "REVOKE"]),
    ("TCL", "트랜잭션 (확정과 취소)", "purple", ["COMMIT", "ROLLBACK", "SAVEPOINT"]),
]


def draw(d):
    P = d.P
    # 맨 위 SQL 노드
    d.box(42, 41, 16, 6.5, P["gray"])
    d.text(50, 44.25, "SQL", size=15, weight="bold")

    w, gap, x0 = 22, 2.5, 2.25
    for i, (name, sub, color, cmds) in enumerate(GROUPS):
        x = x0 + i * (w + gap)
        cx = x + w / 2
        d.arrow(50, 41, cx, 34.6, color=P["edge"], style="-", lw=1.4)
        d.box(x, 2, w, 32, P[color])
        d.text(cx, 30.2, name, size=14, weight="bold")
        d.text(cx, 26.4, sub, size=9.5, color=P["dim"])
        for j, cmd in enumerate(cmds):
            y = 19.5 - j * 5.2
            d.box(cx - 8, y, 16, 4, P["chip"], lw=1.0)
            d.text(cx, y + 2, cmd, size=10)


diagram("03-sql-categories", draw, w=12, h=6, xmax=100, ymax=50)
