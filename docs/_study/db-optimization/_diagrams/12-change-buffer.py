"""12장: Change Buffer가 세컨더리 인덱스 변경을 미뤘다가 병합하는 흐름."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 20, 20, 13, P["purple"])
    d.text(12, 29.4, "INSERT INTO orders", size=9.6, weight="bold")
    d.text(12, 25.6, "(user_id, ...)", size=8.6, color=P["dim"])
    d.text(12, 22.4, "세컨더리 인덱스도 고쳐야 한다", size=8.0, color=P["dim"])

    d.box(29, 19, 25, 15, P["gray"], ec=P["accent"], lw=1.8)
    d.text(41.5, 29.2, "고칠 세컨더리 인덱스 페이지가", size=9.6, weight="bold")
    d.text(41.5, 24.8, "버퍼 풀에 있나?", size=9.6, weight="bold")
    d.arrow(22.3, 26.5, 28.7, 26.5)

    d.box(64, 37, 30, 11, P["green"])
    d.text(79, 44.2, "바로 페이지를 고친다", size=10, weight="bold", color=P["accent"])
    d.text(79, 40.2, "메모리 안에서 끝난다", size=8.8)
    d.arrow(54.3, 31, 63.7, 41.5, color=P["accent"])
    d.text(56.5, 38.6, "있다", size=9.5, color=P["accent"], weight="bold")

    d.box(64, 5, 30, 13, P["brown"])
    d.text(79, 14.2, "Change Buffer에 적어 둔다", size=10, weight="bold", color=P["orange"])
    d.text(79, 10.2, "디스크에서 페이지를 읽지 않는다", size=8.8)
    d.text(79, 7.0, "(랜덤 읽기 I/O를 미룬다)", size=8.2, color=P["dim"])
    d.arrow(54.3, 22, 63.7, 11.5, color=P["orange"])
    d.text(56.5, 14.2, "없다", size=9.5, color=P["orange"], weight="bold")

    d.box(100, 21, 18, 16, P["gray"])
    d.text(109, 32.0, "나중에 병합", size=10, weight="bold")
    d.text(109, 28.0, "그 페이지를 읽을 때", size=8.4)
    d.text(109, 25.0, "또는 한가할 때", size=8.4)
    d.text(109, 22.4, "백그라운드에서", size=8.4, color=P["dim"])
    d.arrow(94.3, 12, 104, 20.7, color=P["orange"], ls="--")

    d.text(2, 4.4, "대상: 고유(UNIQUE)하지 않은 세컨더리 인덱스", size=8.6, color=P["dim"], ha="left")
    d.text(2, 1.6, "MySQL 8.4 기본값: innodb_change_buffering = none (꺼짐)", size=8.6, color=P["dim"], ha="left")


diagram("12-change-buffer", draw, w=12, h=5.0, xmax=120, ymax=50)
