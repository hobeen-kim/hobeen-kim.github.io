"""20장 그림: MVCC 버전 체인. 한 행의 최신 버전은 테이블에, 옛 버전은 언두 로그에 이어지고
트랜잭션마다 자기 스냅샷 시점의 버전을 읽는다(InnoDB 기준)."""
from _common import diagram


def version(d, x, y, w, h, fc, ec, balance, writer, state):
    P = d.P
    d.box(x, y, w, h, fc, ec=ec, lw=1.8)
    d.text(x + 2.2, y + h / 2, "id 1", size=10.5, color=P["dim"], ha="left")
    d.text(x + 12.5, y + h / 2, balance, size=12, ha="left")
    d.text(x + 26, y + h / 2 + 1.25, writer, size=10, ha="left")
    d.text(x + 26, y + h / 2 - 1.35, state, size=9.5, color=P["dim"], ha="left")


def draw(d):
    P = d.P
    # 그룹: 테이블, 언두 로그
    d.box(50, 34.5, 47, 13.5, P["gray"], lw=1.0)
    d.text(51.5, 46.2, "테이블 (클러스터드 인덱스)", size=10, color=P["dim"], ha="left")
    d.box(50, 2, 47, 28, P["gray"], lw=1.0)
    d.text(51.5, 28.2, "언두 로그", size=10, color=P["dim"], ha="left")

    vx, vw, vh = 53, 41, 7.5
    version(d, vx, 36.5, vw, vh, P["brown"], P["orange"], "잔액 70",
            "트랜잭션 300이 씀", "아직 커밋 전")
    version(d, vx, 16.8, vw, vh, P["green"], None, "잔액 80",
            "트랜잭션 200이 씀", "커밋됨")
    version(d, vx, 4.5, vw, vh, P["green"], None, "잔액 100",
            "트랜잭션 100이 씀", "커밋됨")

    # 롤 포인터 (새 버전 -> 옛 버전)
    d.arrow(91, 36.4, 91, 24.5, color=P["violet"], lw=1.8)
    d.text(90.2, 31.0, "롤 포인터", size=9.5, color=P["violet"], ha="right")
    d.arrow(91, 16.7, 91, 12.2, color=P["violet"], lw=1.8)

    # 읽는 트랜잭션들
    tx = [
        (40.25, "트랜잭션 300", "자기가 쓴 버전", "읽음: 70"),
        (20.55, "트랜잭션 Tb", "스냅샷: 200까지 커밋", "읽음: 80"),
        (8.25, "트랜잭션 Ta", "스냅샷: 100까지 커밋", "읽음: 100"),
    ]
    for y, name, snap, read in tx:
        d.box(2, y - 3.75, 26, 7.5, P["blue"])
        d.text(15, y + 1.3, name, size=11.5)
        d.text(15, y - 1.5, snap, size=9.5, color=P["dim"])
        d.arrow(28.3, y, 52.7, y, color=P["accent"])
        d.text(40.5, y + 1.6, read, size=10.5, color=P["accent"])


diagram("20-mvcc-version-chain", draw, w=12, h=5.6, xmax=100, ymax=49)
