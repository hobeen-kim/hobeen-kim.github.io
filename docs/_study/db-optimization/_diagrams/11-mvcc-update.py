"""11장: 같은 UPDATE를 PostgreSQL(새 버전 추가)과 InnoDB(제자리 수정 + 언두 로그)가 처리하는 방식."""
from _common import diagram


def draw(d):
    P = d.P
    ax = d.ax
    d.text(60, 57.5, "UPDATE users SET name = 'Bob' WHERE id = 1;", size=10.5, color=P["dim"])
    ax.plot([60, 60], [3, 53], color=P["edge"], lw=1, ls=":")

    # ---- PostgreSQL ----
    d.text(30, 51, "PostgreSQL", size=13, weight="bold")
    d.box(4, 12, 52, 34, P["gray"])
    d.text(6.5, 42.5, "테이블 파일(힙) · 페이지 0", size=9.5, color=P["dim"], ha="left")

    d.box(6.5, 25, 20, 12, P["brown"])
    d.text(16.5, 33.6, "lp 1 · 'Alice'", size=10.5, weight="bold")
    d.text(16.5, 29.0, "xmin 1024 · xmax 1025", size=8.8)
    d.text(16.5, 21.5, "옛 버전 → Dead Tuple", size=9.2, color=P["orange"], weight="bold")

    d.box(33.5, 25, 20, 12, P["green"])
    d.text(43.5, 33.6, "lp 2 · 'Bob'", size=10.5, weight="bold")
    d.text(43.5, 29.0, "xmin 1025 · xmax 0", size=8.8)
    d.text(43.5, 21.5, "새 버전 (지금 보이는 행)", size=9.2, color=P["accent"], weight="bold")

    d.arrow(26.8, 31, 33.2, 31)
    d.text(30, 33.8, "다음 버전", size=8.5, color=P["dim"])
    d.text(30, 15.5, "두 버전이 같은 테이블 파일에 함께 남는다", size=9, color=P["dim"])
    d.text(30, 6.5, "아무도 옛 버전을 안 보게 되면 VACUUM이 치운다", size=9.5)

    # ---- InnoDB ----
    d.text(90, 51, "MySQL(InnoDB)", size=13, weight="bold")
    d.box(64, 30, 52, 16, P["gray"])
    d.text(66.5, 42.5, "클러스터드 인덱스 · 리프 페이지", size=9.5, color=P["dim"], ha="left")
    d.box(73, 31.5, 34, 8.5, P["green"])
    d.text(90, 37.2, "id 1 · 'Bob'  (제자리에서 바꿈)", size=10, weight="bold")
    d.text(90, 33.4, "롤백 포인터(DB_ROLL_PTR)를 함께 저장", size=8.5, color=P["dim"])

    d.box(64, 10, 52, 15, P["gray"])
    d.text(66.5, 22, "언두 로그", size=9.5, color=P["dim"], ha="left")
    d.box(73, 11.5, 34, 8.5, P["brown"])
    d.text(90, 17.2, "name = 'Alice'  (옛 값)", size=10, weight="bold")
    d.text(90, 13.4, "옛 스냅샷은 여기서 되돌려 읽는다", size=8.5, color=P["dim"])

    d.arrow(90, 31.2, 90, 20.3, color=P["orange"])
    d.text(91.5, 27.6, "옛 값을 가리킨다", size=8.5, color=P["orange"], ha="left")
    d.text(90, 6.5, "아무도 옛 값을 안 보게 되면 퍼지(purge)가 지운다", size=9.5)


diagram("11-mvcc-update", draw, w=12.5, h=6.25, xmax=120, ymax=60)
