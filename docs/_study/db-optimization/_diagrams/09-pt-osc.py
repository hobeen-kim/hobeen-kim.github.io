"""9장: pt-online-schema-change 동작 (트리거로 변경을 따라잡고, 청크 복사 후 RENAME)."""
from _common import diagram


def draw(d):
    P = d.P
    # 애플리케이션
    d.box(3, 39, 26, 9, P["purple"])
    d.text(16, 45, "애플리케이션", size=11, weight="bold")
    d.text(16, 41.5, "INSERT / UPDATE / DELETE", size=9.5)

    # 원본 테이블과 트리거
    d.box(3, 13, 30, 20, P["blue"])
    d.text(18, 29.5, "orders (원본)", size=11.5, weight="bold")
    d.text(18, 25.6, "기존 행 수천만 개", size=9.5, color=P["dim"])
    for i, (name, x) in enumerate((("_ins", 5), ("_upd", 14.5), ("_del", 24))):
        d.box(x, 15, 8, 5, P["chip"], ec=P["orange"])
        d.text(x + 4, 17.5, name, size=9.5, color=P["orange"], weight="bold")
    d.text(18, 22, "트리거 pt_osc_mydb_orders", size=9, color=P["orange"])

    # 새 테이블
    d.box(64, 13, 33, 20, P["green"])
    d.text(80.5, 29.5, "_orders_new (새 구조)", size=11.5, weight="bold")
    d.text(80.5, 25.6, "ALTER가 이미 적용된 빈 테이블", size=9.5, color=P["dim"])
    d.text(80.5, 18.5, "복사된 행 + 트리거가 옮긴 변경", size=9.5)

    # pt-osc 도구
    d.box(64, 39, 33, 9, P["gray"])
    d.text(80.5, 45, "pt-online-schema-change", size=11, weight="bold")
    d.text(80.5, 41.5, "부하를 보며 멈췄다 이어 가기", size=9.5, color=P["dim"])

    # 1. 앱 쓰기
    d.arrow(16, 39, 16, 33.4, color=P["violet"])
    d.text(17.5, 36.2, "1 평소처럼 쓴다", size=9.5, color=P["violet"], ha="left")
    # 2. 트리거가 같은 트랜잭션에서 새 테이블에도 반영
    d.arrow(33.2, 17.5, 63.8, 17.5, color=P["orange"])
    d.text(48.5, 15.0, "2 같은 트랜잭션에서 REPLACE / DELETE IGNORE", size=9.3, color=P["orange"])
    # 3. 청크 복사
    d.arrow(33.2, 27, 63.8, 27, color=P["accent"])
    d.text(48.5, 24.6, "3 청크 복사 (기본 1000행씩)", size=9.5, color=P["accent"])
    d.arrow(72, 39, 57, 27.9, color=P["dim"], ls="--", lw=1.3)
    d.text(64.5, 35.0, "실행·속도 조절", size=9, color=P["dim"], ha="right")

    # 4~5. 교체
    d.box(3, 2, 94, 8, P["chip"])
    d.text(50, 7.3, "4 RENAME TABLE orders TO _orders_old, _orders_new TO orders  (한 번에 바꿔치기, 아주 짧은 락)",
           size=10)
    d.text(50, 3.9, "5 트리거와 _orders_old 삭제 (기본값)", size=9.8, color=P["dim"])


diagram("09-pt-osc", draw, w=12, h=6, xmax=100, ymax=50)
