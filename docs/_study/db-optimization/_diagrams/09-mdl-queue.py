"""9장: 메타데이터 락 대기 줄. 긴 트랜잭션 뒤의 INSTANT ALTER가 뒤따르는 SELECT까지 막는다."""
from _common import diagram


def draw(d):
    P = d.P
    # 테이블(문)과 그 안의 세션 A
    d.box(2, 10, 23, 30, P["gray"])
    d.text(13.5, 36.5, "orders 테이블", size=11.5, weight="bold")
    d.box(4, 14, 19, 17, P["green"])
    d.text(13.5, 26.5, "세션 A", size=11, weight="bold")
    d.text(13.5, 22.3, "트랜잭션 진행 중\n(커밋 전)", size=9.5)
    d.text(13.5, 16.8, "SHARED_READ 보유", size=9.5, color=P["accent"], weight="bold")

    queue = [
        ("세션 B", "ALTER TABLE ...\nALGORITHM=INSTANT", "EXCLUSIVE 대기", 30, True),
        ("세션 C", "SELECT ...\nWHERE id = 2", "SHARED_READ 대기", 49, False),
        ("세션 D", "SELECT ...", "SHARED_READ 대기", 67, False),
        ("세션 E", "INSERT ...", "SHARED_WRITE 대기", 84, False),
    ]
    for name, sql, lock, x, is_alter in queue:
        ec = P["orange"] if is_alter else P["edge"]
        fc = P["brown"] if is_alter else P["chip"]
        d.box(x, 15, 15, 17, fc, ec=ec, lw=1.8 if is_alter else 1.4)
        d.text(x + 7.5, 28.5, name, size=11, weight="bold")
        d.text(x + 7.5, 23.0, sql, size=9.2)
        d.text(x + 7.5, 17.6, lock, size=9.2, color=P["orange"], weight="bold")

    # 기다림 화살표 (오른쪽에서 왼쪽으로)
    d.arrow(30, 23.5, 25.3, 23.5, color=P["orange"])
    d.arrow(49, 23.5, 45.3, 23.5, color=P["dim"])
    d.arrow(67, 23.5, 64.3, 23.5, color=P["dim"])
    d.arrow(84, 23.5, 82.3, 23.5, color=P["dim"])

    d.text(64, 37, "Waiting for table metadata lock (먼저 온 순서대로 줄을 선다)",
           size=10.5, color=P["dim"])

    # lock_wait_timeout 메모
    d.arrow(37.5, 15, 37.5, 8.6, color=P["violet"], ls="--")
    d.text(39.5, 6.6, "lock_wait_timeout이 지나면 B가 에러(1205)로 빠지고, C부터 바로 통과한다",
           size=9.8, color=P["violet"], ha="left")


diagram("09-mdl-queue", draw, w=12, h=5.4, xmax=100, ymax=45)
