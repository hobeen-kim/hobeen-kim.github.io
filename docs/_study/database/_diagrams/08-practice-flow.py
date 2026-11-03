"""8장 11절 실습 흐름(옛 mermaid): orders → GROUP BY 월별 집계 → RANK / AVG OVER ROWS / LAG (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    d.box(2, 16, 20, 12, P["gray"])
    d.text(12, 23.8, "원시 데이터", size=11, weight="bold")
    d.text(12, 19.6, "orders 테이블", size=10, color=P["dim"])

    d.box(31, 15, 24, 14, P["blue"])
    d.text(43, 24.6, "GROUP BY", size=11, weight="bold")
    d.text(43, 20.6, "월별 집계", size=10.5)
    d.text(43, 17.3, "서브쿼리 monthly (실습 1)", size=8.8, color=P["dim"])
    d.arrow(22.3, 22, 30.7, 22, color=P["accent"], lw=2.0)

    branches = [
        (35.5, "RANK()", "매출 순위", "실습 2"),
        (22.0, "AVG() OVER ROWS", "이동 평균", "실습 3"),
        (8.5, "LAG()", "전월 비교", "실습 4"),
    ]
    for y, fn, what, tag in branches:
        d.box(66, y - 5, 30, 10, P["green"])
        d.text(81, y + 1.8, fn, size=10.5, weight="bold")
        d.text(81, y - 2.0, f"{what} · {tag}", size=9.8, color=P["dim"])
        d.arrow(55.3, 22, 65.7, y, color=P["accent"], lw=1.8)


diagram("08-practice-flow", draw, w=11, h=4.4, xmax=100, ymax=44)
