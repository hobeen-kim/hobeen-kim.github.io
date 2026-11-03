"""3장 5절 컬렉션 Fetch Join + 페이징: 행 기준 LIMIT은 항목을 자르므로 메모리에서 자른다 (light/dark PNG)."""
from _common import diagram

ROWS = [("주문 1", "키보드"), ("주문 1", "마우스"), ("주문 1", "모니터"),
        ("주문 2", "의자"), ("주문 2", "책상"), ("주문 3", "조명")]


def row_table(d, x, y_top, rows, colors, cut=None, rh=3.6, w1=10, w2=11):
    P = d.P
    d.box(x, y_top - rh, w1, rh, P["gray"], lw=1.0)
    d.text(x + w1 / 2, y_top - rh / 2, "주문", size=8.6, weight="bold")
    d.box(x + w1, y_top - rh, w2, rh, P["gray"], lw=1.0)
    d.text(x + w1 + w2 / 2, y_top - rh / 2, "항목", size=8.6, weight="bold")
    for i, (o, it) in enumerate(rows):
        yy = y_top - rh * (i + 2)
        fc = colors[o]
        d.box(x, yy, w1, rh, fc, lw=1.0)
        d.box(x + w1, yy, w2, rh, fc, lw=1.0)
        d.text(x + w1 / 2, yy + rh / 2, o, size=8.4)
        d.text(x + w1 + w2 / 2, yy + rh / 2, it, size=8.4)
    if cut is not None:
        yc = y_top - rh * (cut + 1)
        d.ax.plot([x - 1.5, x + w1 + w2 + 1.5], [yc, yc], color=P["orange"], lw=2.0,
                  ls=(0, (5, 3)), zorder=6)


def draw(d):
    P = d.P
    colors = {"주문 1": P["blue"], "주문 2": P["green"], "주문 3": P["purple"]}
    # 왼쪽: 조인 결과 6행
    d.text(12, 51, "조인 결과 (6행)", size=10, weight="bold")
    row_table(d, 1.5, 48.5, ROWS, colors)

    # 위 갈래: SQL에서 LIMIT 2를 건다면
    d.arrow(24.5, 41.5, 37.5, 41.5, color=P["orange"])
    d.text(31, 44.2, "SQL에서\nLIMIT 2 (행 기준)", size=8.6, color=P["orange"])
    row_table(d, 39, 48.5, ROWS[:2], colors, cut=None)
    d.box(66, 37.5, 32, 9, P["chip"], ec=P["orange"], lw=1.4)
    d.text(82, 42, "주문 1의 항목이 2개로 잘린다\n(실제 3개) → 틀린 결과", size=9, color=P["orange"])
    d.arrow(60.8, 42, 65.7, 42, color=P["orange"])

    # 아래 갈래: Hibernate가 실제로 하는 일
    d.arrow(24.5, 20, 37.5, 20, color=P["accent"])
    d.text(31, 23.4, "LIMIT 없이\n6행 전부 읽기", size=8.6, color=P["accent"])
    d.box(38, 6, 25, 26, P["gray"])
    d.text(50.5, 29, "애플리케이션 메모리", size=9.2, weight="bold")
    for i, (o, n) in enumerate([("주문 1", 3), ("주문 2", 2), ("주문 3", 1)]):
        yy = 22 - i * 5.5
        d.box(40.5, yy - 2, 20, 4.4, colors[o], lw=1.0)
        d.text(50.5, yy + 0.2, f"{o} (항목 {n}개)", size=8.6)
    d.arrow(63.5, 19, 71.5, 19, color=P["accent"])
    d.box(72, 11, 26, 16, P["chip"], ec=P["accent"], lw=1.4)
    d.text(85, 22.5, "앞의 2건만 반환", size=9.4, weight="bold", color=P["accent"])
    d.text(85, 17.3, "주문 1, 주문 2", size=9)
    d.text(85, 13.6, "나머지는 버린다", size=8.6, color=P["dim"])
    d.text(50.5, 2.6, "경고: HHH90003004 ... applying in memory", size=8.6, color=P["orange"])


diagram("03-collection-paging", draw, w=12, h=6.6, xmax=100, ymax=55)
