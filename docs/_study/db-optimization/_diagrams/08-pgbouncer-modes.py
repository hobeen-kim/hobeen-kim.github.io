"""CH8 7절 PgBouncer 풀 모드별로 서버 커넥션 하나를 클라이언트 A, B가 나눠 쓰는 모습 (light/dark PNG)."""
from _common import diagram

ROWS = [
    (37, "session 모드", "클라이언트가 끊을 때 반납"),
    (22, "transaction 모드", "트랜잭션이 끝나면 반납"),
    (7, "statement 모드", "문장이 끝나면 반납"),
]


def blk(d, x1, x2, y, who, label=None):
    P = d.P
    fc = "blue" if who == "A" else "purple"
    d.box(x1, y - 2.6, x2 - x1, 5.2, P[fc], lw=1.0)
    d.text((x1 + x2) / 2, y, label or who, size=8.6)


def draw(d):
    P = d.P
    ax = d.ax
    for y, name, sub in ROWS:
        d.text(1, y + 1.4, name, size=9.8, weight="bold", ha="left")
        d.text(1, y - 2.0, sub, size=8.2, ha="left", color=P["dim"])
        d.box(23, y - 3.4, 74, 6.8, P["chip"], lw=0.8)

    y = ROWS[0][0]
    blk(d, 24, 66, y, "A", "A 전용 (쉬는 동안에도 붙잡음)")
    blk(d, 66, 92, y, "B", "B")
    d.box(36, y + 4.2, 30, 4.0, P["chip"], ec=P["violet"], lw=1.2)
    d.text(51, y + 6.2, "B는 A가 끊을 때까지 대기", size=8.2, color=P["violet"])

    y = ROWS[1][0]
    for x1, x2, who, label in ((24, 36, "A", "A 트랜잭션"), (38, 48, "B", "B 트랜잭션"),
                               (52, 62, "A", "A"), (65, 74, "B", "B"), (78, 86, "A", "A")):
        blk(d, x1, x2, y, who, label)

    y = ROWS[2][0]
    x = 24
    for i in range(9):
        who = "A" if i % 2 == 0 else "B"
        blk(d, x, x + 4.2, y, who)
        x += 5.2
    d.text(88.5, y, "여러 문장\n트랜잭션 불가", size=8.2, color=P["orange"])

    d.arrow(23, 0.8, 97, 0.8, color=P["dim"], lw=1.2)
    d.text(21.5, 0.8, "시간", size=8.4, color=P["dim"], ha="right")


diagram("08-pgbouncer-modes", draw, w=13, h=6.0, xmax=100, ymax=46)
