"""3장 5절 컬렉션 두 개를 함께 조인하면 항목 3개 × 결제 2건 = 6행 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    items = ["키보드", "마우스", "모니터"]
    pays = ["결제 1 (30000)", "결제 2 (20000)"]
    # 주문
    d.box(2, 20, 15, 10, P["gray"])
    d.text(9.5, 25, "주문 1", size=10.5, weight="bold")
    # 항목 목록
    d.text(30, 46.5, "orderItems (3개)", size=9.6, weight="bold", color=P["accent"])
    for i, it in enumerate(items):
        y = 40 - i * 5.6
        d.box(22, y, 16, 4.6, P["blue"], lw=1.0)
        d.text(30, y + 2.3, it, size=9)
    # 결제 목록
    d.text(30, 15.5, "payments (2건)", size=9.6, weight="bold", color=P["violet"])
    for i, pa in enumerate(pays):
        y = 9 - i * 5.6
        d.box(22, y, 16, 4.6, P["purple"], lw=1.0)
        d.text(30, y + 2.3, pa, size=8.6)
    d.arrow(17.2, 27, 21.6, 36, color=P["accent"], lw=1.4)
    d.arrow(17.2, 23, 21.6, 10, color=P["violet"], lw=1.4)

    # 조인 결과 6행
    d.arrow(39.5, 25, 49.5, 25, color=P["orange"])
    d.text(44.5, 28, "함께 조인", size=8.8, color=P["orange"])
    x0, y0, rh = 51, 44, 5.6
    d.box(x0, y0, 14, 4.6, P["gray"], lw=1.0)
    d.text(x0 + 7, y0 + 2.3, "항목", size=8.8, weight="bold")
    d.box(x0 + 14, y0, 18, 4.6, P["gray"], lw=1.0)
    d.text(x0 + 23, y0 + 2.3, "결제", size=8.8, weight="bold")
    r = 0
    for it in items:
        for pa in pays:
            y = y0 - rh * (r + 1)
            d.box(x0, y, 14, 4.6, P["blue"], lw=1.0)
            d.text(x0 + 7, y + 2.3, it, size=8.6)
            d.box(x0 + 14, y, 18, 4.6, P["purple"], lw=1.0)
            d.text(x0 + 23, y + 2.3, pa, size=8.2)
            r += 1
    d.box(86, 18, 13, 14, P["chip"], ec=P["orange"], lw=1.4)
    d.text(92.5, 27.5, "3 × 2", size=11, weight="bold", color=P["orange"])
    d.text(92.5, 22.3, "= 6행", size=11, weight="bold", color=P["orange"])


diagram("03-cartesian-product", draw, w=12, h=6, xmax=100, ymax=50)
