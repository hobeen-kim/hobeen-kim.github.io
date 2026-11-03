"""12장: innodb_flush_log_at_trx_commit 값별로 리두 로그가 디스크까지 가는 시점과 장애 때 잃는 범위."""
from _common import diagram



def draw(d):
    P = d.P
    cols = [(6, "로그 버퍼", "mysqld 메모리"), (38, "OS 페이지 캐시", "커널 메모리"),
            (70, "디스크", "리두 로그 파일")]
    for x, t, s in cols:
        d.text(x + 10, 50.2, t, size=10.2, weight="bold")
        d.text(x + 10, 46.8, s, size=8.4, color=P["dim"])
    rows = [
        (35, "값 1", "기본값", ("커밋마다 write", False), ("커밋마다 fsync", False),
         ["잃지 않는다"], P["accent"]),
        (21, "값 2", "", ("커밋마다 write", False), ("1초마다 fsync", True),
         ["mysqld 장애: 잃지 않는다", "OS 장애·정전: 최대 약 1초"], P["orange"]),
        (7, "값 0", "", ("1초마다 write", True), ("1초마다 fsync", True),
         ["mysqld 장애도", "최대 약 1초를 잃는다"], P["orange"]),
    ]
    for y, name, sub, w1, w2, lost, lc in rows:
        d.text(2, y + 4.4, name, size=10.5, weight="bold", ha="left")
        if sub:
            d.text(2, y + 1.0, sub, size=8.4, color=P["dim"], ha="left")
        for x, _, _ in cols:
            d.box(x + 2, y, 16, 7, P["gray"] if x != 70 else P["green"])
        for x, _, _ in cols:
            d.text(x + 10, y + 3.5, "리두 로그", size=8.4, color=P["dim"])
        for (lab, dashed), x1 in ((w1, 24), (w2, 56)):
            d.arrow(x1 + 0.6, y + 3.5, x1 + 13.4, y + 3.5,
                    color=P["orange"] if dashed else P["accent"], ls="--" if dashed else "-")
            d.text(x1 + 7, y + 7.6, lab, size=8.4,
                   color=P["orange"] if dashed else P["accent"])
        for i, line in enumerate(lost):
            d.text(92, y + 4.8 - i * 3.2, line, size=8.6, color=lc, ha="left")


diagram("12-flush-log", draw, w=12, h=5.4, xmax=120, ymax=54)
