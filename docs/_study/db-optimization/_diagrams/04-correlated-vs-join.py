"""4장 1절 상관 서브쿼리(행마다 평균 재계산) vs JOIN 변환(평균 1번) (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 왼쪽: 상관 서브쿼리
    d.text(24, 47.5, "상관 서브쿼리", size=10.5, weight="bold", color=P["orange"])
    rows = ["상품 1 (카테고리 1)", "상품 2 (카테고리 2)", "상품 3 (카테고리 3)", "⋮", "상품 50,000"]
    for i, r in enumerate(rows):
        y = 39 - i * 6.6
        if r == "⋮":
            d.text(10.5, y + 2.2, "⋮", size=12, color=P["dim"])
            continue
        d.box(1.5, y, 18, 4.6, P["blue"], lw=1.0)
        d.text(10.5, y + 2.3, r, size=8.4)
        d.arrow(19.8, y + 2.3, 27.6, 25, color=P["orange"], lw=1.2)
    d.box(28, 18, 19, 14, P["brown"])
    d.text(37.5, 27.6, "서브쿼리", size=9.6, weight="bold")
    d.text(37.5, 22.2, "같은 카테고리\n평균 다시 계산\n(매번 500행)", size=8.4)
    d.box(10, 1.2, 34, 5.4, P["chip"], ec=P["orange"], lw=1.4)
    d.text(27, 3.9, "50,000번 × 500행 = 2,500만 행", size=9.2, weight="bold", color=P["orange"])

    d.ax.plot([50, 50], [3, 48], color=P["edge"], lw=1.0, ls=(0, (3, 3)))

    # 오른쪽: JOIN 변환
    d.text(76, 47.5, "JOIN 변환", size=10.5, weight="bold", color=P["accent"])
    d.box(53, 34, 17, 8, P["blue"])
    d.text(61.5, 38, "products\n50,000행", size=8.8)
    d.arrow(70.3, 38, 74.6, 38, color=P["accent"])
    d.box(75, 33, 23, 10, P["green"])
    d.text(86.5, 38, "GROUP BY 카테고리\n평균 100행 (1번)", size=8.8)
    d.box(53, 17, 17, 8, P["blue"])
    d.text(61.5, 21, "products\n50,000행", size=8.8)
    d.arrow(86.5, 32.7, 80, 23.5, color=P["accent"])
    d.arrow(70.3, 21, 73.6, 21, color=P["accent"])
    d.box(74, 16, 15, 10, P["purple"])
    d.text(81.5, 21, "JOIN 후\nprice > avg", size=8.8)
    d.arrow(89.3, 21, 92.2, 21, color=P["accent"])
    d.box(92.5, 17.5, 6.5, 7, P["chip"], ec=P["accent"], lw=1.2)
    d.text(95.75, 21, "결과", size=8.6)
    d.box(56, 1.2, 40, 5.4, P["chip"], ec=P["accent"], lw=1.4)
    d.text(76, 3.9, "집계 1번 + 50,000행 비교", size=9.2, weight="bold", color=P["accent"])


diagram("04-correlated-vs-join", draw, w=12, h=6, xmax=100, ymax=50)
