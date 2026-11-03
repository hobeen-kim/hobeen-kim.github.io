"""20장 그림: MVCC 구현 비교. InnoDB는 옛 버전을 언두 로그에, PostgreSQL은 테이블 안에 둔다.
PostgreSQL 쪽 ctid, xmin, xmax 값은 PostgreSQL 18.6에서 UPDATE 두 번 뒤 pageinspect로 본 실제 값이다."""
from _common import diagram


def draw(d):
    P = d.P
    # (가) InnoDB
    d.text(24.5, 46.5, "(가) MySQL(InnoDB)", size=12.5)
    d.box(2, 30.5, 45, 12, P["gray"], lw=1.0)
    d.text(3.5, 40.8, "테이블 (클러스터드 인덱스)", size=9.5, color=P["dim"], ha="left")
    d.box(5, 32, 39, 6.5, P["green"], lw=1.8)
    d.text(8, 35.25, "id 1", size=10, color=P["dim"], ha="left")
    d.text(17, 35.25, "잔액 70", size=11.5, ha="left")
    d.text(41, 35.25, "최신 버전", size=10, ha="right")

    d.box(2, 2.5, 45, 23.5, P["gray"], lw=1.0)
    d.text(3.5, 24.3, "언두 로그", size=9.5, color=P["dim"], ha="left")
    d.box(5, 13.5, 39, 6.5, P["chip"], lw=1.4)
    d.text(17, 16.75, "잔액 80", size=11.5, ha="left")
    d.text(41, 16.75, "옛 버전", size=10, color=P["dim"], ha="right")
    d.box(5, 4.5, 39, 6.5, P["chip"], lw=1.4)
    d.text(17, 7.75, "잔액 100", size=11.5, ha="left")
    d.text(41, 7.75, "옛 버전", size=10, color=P["dim"], ha="right")
    d.arrow(11, 31.9, 11, 20.2, color=P["violet"])
    d.text(12, 27.5, "롤 포인터 (새 버전에서 옛 버전으로)", size=9.5, color=P["violet"], ha="left")
    d.arrow(11, 13.4, 11, 11.2, color=P["violet"])
    d.text(46.3, 3.6, "정리: purge 스레드", size=9.5, color=P["orange"], ha="right")

    d.ax.plot([50.5, 50.5], [2, 47], color=P["edge"], lw=0.8, ls=":")

    # (나) PostgreSQL
    d.text(76, 46.5, "(나) PostgreSQL", size=12.5)
    d.box(53, 2.5, 45, 40, P["gray"], lw=1.0)
    d.text(54.5, 40.8, "테이블 (힙 페이지 0)", size=9.5, color=P["dim"], ha="left")
    rows = [
        (31, "(0,1)", "잔액 100", "xmin 845  xmax 846", False),
        (19.5, "(0,3)", "잔액 80", "xmin 846  xmax 847", False),
        (8, "(0,4)", "잔액 70", "xmin 847  xmax 0", True),
    ]
    for y, ctid, bal, xs, live in rows:
        d.box(56, y, 39, 7, P["green"] if live else P["chip"], lw=1.8 if live else 1.4)
        d.text(58, y + 3.5, ctid, size=10, color=P["dim"], ha="left")
        d.text(65, y + 4.6, bal, size=11.5, ha="left")
        d.text(65, y + 1.9, xs, size=9.5, color=P["dim"], ha="left")
        d.text(93, y + 3.5, "최신 버전" if live else "죽은 버전", size=10,
               color=P["text"] if live else P["orange"], ha="right")
    d.arrow(60, 30.9, 60, 26.6, color=P["violet"])
    d.arrow(60, 19.4, 60, 15.1, color=P["violet"])
    d.text(61.2, 28.75, "ctid (옛 버전에서 새 버전으로)", size=9.5, color=P["violet"], ha="left")
    d.text(97.3, 3.6, "정리: VACUUM", size=9.5, color=P["orange"], ha="right")


diagram("20-mvcc-innodb-vs-postgres", draw, w=12, h=5.6, xmax=100, ymax=49)
