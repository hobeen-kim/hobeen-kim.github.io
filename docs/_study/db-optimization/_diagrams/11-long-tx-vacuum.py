"""11장: 오래 열린 트랜잭션이 VACUUM을 막는 과정 (PostgreSQL 18.6에서 재현한 순서)."""
from _common import diagram


def draw(d):
    P = d.P
    ax = d.ax
    # 레인 이름
    d.text(2, 37.6, "세션 A", size=11, weight="bold", ha="left")
    d.text(2, 34.0, "REPEATABLE READ", size=8.2, color=P["dim"], ha="left")
    d.text(2, 19.6, "세션 B", size=11, weight="bold", ha="left")
    d.text(2, 16.0, "UPDATE와 VACUUM", size=8.2, color=P["dim"], ha="left")

    # 세션 A
    d.box(15, 31, 15, 10, P["purple"])
    d.text(22.5, 37.7, "BEGIN", size=9.5, weight="bold")
    d.text(22.5, 34.0, "SELECT: 스냅샷", size=8.6)
    d.box(31, 33, 55, 6, P["gray"])
    d.text(58.5, 36.0, "열어 둔 채 아무것도 안 한다 (idle in transaction)", size=9, color=P["dim"])
    d.box(87, 31, 12, 10, P["purple"])
    d.text(93, 36.0, "COMMIT", size=9.5, weight="bold")

    # 세션 B
    d.box(33, 14, 16, 9, P["blue"])
    d.text(41, 20.2, "UPDATE", size=9.5, weight="bold")
    d.text(41, 16.6, "10만 행", size=8.6)
    d.box(53, 14, 16, 9, P["blue"])
    d.text(61, 18.5, "VACUUM", size=9.5, weight="bold")
    d.box(102, 14, 16, 9, P["blue"])
    d.text(110, 18.5, "VACUUM", size=9.5, weight="bold")
    d.arrow(49.3, 18.5, 52.7, 18.5)

    d.text(61, 10.6, "0개 회수", size=9, color=P["orange"], weight="bold")
    d.text(61, 7.6, "10만 개는 아직 못 지움", size=8.6, color=P["orange"])
    d.text(110, 10.6, "10만 개 회수", size=9, color=P["accent"], weight="bold")

    # A의 스냅샷이 막는다
    d.arrow(61, 32.7, 61, 23.4, color=P["orange"], ls="--")
    d.text(62.5, 27.8, "A가 옛 버전을 볼 수도 있어서 지우지 못한다", size=8.6,
           color=P["orange"], ha="left")
    # COMMIT 뒤
    d.arrow(99.3, 33, 104, 23.4, color=P["accent"], ls="--")

    # 시간 축
    d.arrow(15, 3.0, 118, 3.0, color=P["edge"], lw=1.4)
    d.text(14, 3.0, "시간", size=8.6, color=P["dim"], ha="right")


diagram("11-long-tx-vacuum", draw, w=12, h=4.4, xmax=120, ymax=44)
