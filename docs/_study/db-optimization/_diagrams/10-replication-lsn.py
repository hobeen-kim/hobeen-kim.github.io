"""10장: PostgreSQL 복제의 WAL 위치들 (replay_lsn ≤ flush_lsn ≤ write_lsn ≤ sent_lsn ≤ 현재 위치)."""
from _common import diagram


def draw(d):
    P = d.P
    ax = d.ax
    y0, h = 16, 6
    marks = [(16, "replay_lsn", "레플리카가\nDB에 적용"),
             (36, "flush_lsn", "레플리카가\nfsync 완료"),
             (52, "write_lsn", "레플리카가\n디스크에 씀"),
             (68, "sent_lsn", "프라이머리가\n보냄"),
             (86, "pg_current_wal_lsn()", "프라이머리가\n지금 쓴 곳")]
    # WAL 막대: 이미 적용된 부분
    d.box(4, y0, 12, h, P["green"])
    d.text(10, y0 + h / 2, "적용 끝", size=9.2)
    segs = [(16, 36, "적용 대기", P["blue"]),
            (36, 52, "fsync 대기", P["blue"]),
            (52, 68, "전송 중", P["purple"]),
            (68, 86, "아직 안 보냄", P["brown"])]
    for x1, x2, label, fc in segs:
        d.box(x1, y0, x2 - x1, h, fc)
        d.text((x1 + x2) / 2, y0 + h / 2, label, size=9.4)
    d.arrow(86.5, y0 + h / 2, 96, y0 + h / 2, color=P["dim"], lw=1.4)
    d.text(96.5, y0 + h / 2 + 3.2, "WAL이\n쌓이는 쪽", size=8.5, color=P["dim"], ha="right")

    for x, name, desc in marks:
        ax.plot([x, x], [y0 - 1.5, y0 + h + 1.5], color=P["text"], lw=1.6, zorder=5)
        d.text(x, y0 + h + 3.2, name, size=9.4, weight="bold")
        d.text(x, y0 - 5.2, desc, size=8.8, color=P["dim"])

    # 위: 전체 지연
    yb = 33
    ax.plot([16, 86], [yb, yb], color=P["orange"], lw=1.4)
    ax.plot([16, 16], [yb - 1.2, yb + 1.2], color=P["orange"], lw=1.4)
    ax.plot([86, 86], [yb - 1.2, yb + 1.2], color=P["orange"], lw=1.4)
    d.text(51, yb + 2.6, "복제 지연(바이트) = pg_current_wal_lsn() - replay_lsn", size=9.8,
           color=P["orange"])

    # 아래: 누가 알려 주는 위치인가
    yg = 3.5
    ax.plot([16, 52], [yg, yg], color=P["violet"], lw=1.2)
    d.text(34, yg - 2.0, "레플리카가 보고한 위치", size=8.8, color=P["violet"])
    ax.plot([68, 86], [yg, yg], color=P["accent"], lw=1.2)
    d.text(77, yg - 2.0, "프라이머리가 아는 위치", size=8.8, color=P["accent"])


diagram("10-replication-lsn", draw, w=12, h=4.8, xmax=100, ymax=40)
