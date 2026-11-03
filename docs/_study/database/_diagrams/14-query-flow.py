"""14장: SQL이 파서, 옵티마이저, 실행 엔진을 거쳐 결과가 되는 흐름 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    # SQL
    d.box(1, 19, 17, 13, P["gray"])
    d.text(9.5, 29.2, "SQL", size=11, weight="bold")
    d.text(9.5, 24.6, "SELECT *\nFROM orders\nWHERE customer_id = 42", size=9.5, color=P["dim"])
    d.arrow(18.5, 25.5, 22, 25.5)

    # 파서
    d.box(22.5, 19, 11, 13, P["blue"])
    d.text(28, 27.6, "파서", size=12, weight="bold")
    d.text(28, 22.8, "문법 검사", size=9.5, color=P["dim"])
    d.arrow(34, 25.5, 37.5, 25.5)

    # 옵티마이저와 후보 계획
    d.box(38, 13, 34, 23, P["purple"])
    d.text(55, 33.2, "옵티마이저", size=12, weight="bold")
    d.box(40, 24, 30, 6, P["chip"])
    d.text(41.5, 27, "후보 1  풀 테이블 스캔", size=10, ha="left")
    d.text(68.5, 27, "비용 10,084", size=10, ha="right", color=P["dim"])
    d.box(40, 15.5, 30, 6, P["chip"], ec=P["accent"], lw=2.4)
    d.text(41.5, 18.5, "후보 2  인덱스로 찾기", size=10, ha="left")
    d.text(68.5, 18.5, "비용 3.85", size=10, ha="right", color=P["accent"], weight="bold")

    # 통계 정보
    d.box(41, 1.5, 28, 8, P["green"])
    d.text(55, 7.2, "통계 정보", size=10.5, weight="bold")
    d.text(55, 3.9, "행 수 99,783 · 고유값 10,067", size=9.2, color=P["dim"])
    d.arrow(55, 9.8, 55, 12.7)

    # 실행 계획 → 실행 엔진 → 결과
    d.arrow(72.5, 18.5, 79.5, 25.5)
    d.text(77.6, 19.3, "실행 계획", size=9.5, color=P["accent"], weight="bold")
    d.box(80, 19, 11, 13, P["brown"])
    d.text(85.5, 27.6, "실행 엔진", size=11, weight="bold")
    d.text(85.5, 22.8, "계획대로 읽기", size=9, color=P["dim"])
    d.arrow(91.5, 25.5, 93.5, 25.5)
    d.box(94, 20.5, 5.5, 10, P["gray"])
    d.text(96.75, 25.5, "결과\n11행", size=9.5)

    # EXPLAIN은 계획까지만
    d.box(76, 3, 21, 7.5, P["chip"])
    d.text(86.5, 6.75, "EXPLAIN: 실행 계획만 출력", size=9.5, color=P["orange"], weight="bold")
    d.arrow(77.5, 18.2, 82, 10.8, color=P["orange"], ls="--", lw=1.4)


diagram("14-query-flow", draw, w=12, h=4.6, xmax=100, ymax=38)
