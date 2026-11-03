"""25장: OLAP 연산 요약. 3차원 데이터 큐브에 다섯 가지 연산을 적용한다."""
from _common import diagram


def op(d, x, y, w, h, title, sub, ex, fc):
    P = d.P
    d.box(x, y, w, h, fc)
    d.text(x + w / 2, y + h - 2.6, title, size=11, weight="bold")
    d.text(x + w / 2, y + h / 2 - 0.4, sub, size=9.2, color=P["dim"])
    d.text(x + w / 2, y + 2.6, ex, size=9.5)


def draw(d):
    P = d.P
    cx0, cy0, cw, ch = 39, 20, 22, 10.5
    d.box(cx0, cy0, cw, ch, P["purple"])
    d.text(50, 27.0, "3차원 데이터 큐브", size=11, weight="bold")
    d.text(50, 22.8, "상품 × 지역 × 시간", size=10)

    W, H = 26, 12
    boxes = [
        (2, 30, "Roll-up", "세부 → 요약", "월별 → 분기별 → 연별", P["blue"], (39, 28.5), (28.2, 35)),
        (2, 3, "Drill-down", "요약 → 세부", "연별 → 분기별 → 월별", P["blue"], (39, 22), (28.2, 11)),
        (72, 30, "Slice", "차원 1개 고정", "시간 = 2024 Q1 → 2차원 단면", P["green"], (61, 28.5), (71.8, 35)),
        (72, 3, "Dice", "여러 차원에 조건", "상품 + 지역 + 시간 → 하위 큐브", P["green"], (61, 22), (71.8, 11)),
        (37, 3, "Pivot", "행과 열을 바꿔 보기", "지역 × 분기 크로스탭", P["brown"], (50, 19.8), (50, 15.2)),
    ]
    for x, y, title, sub, ex, fc, a, b in boxes:
        op(d, x, y, W, H, title, sub, ex, fc)
        d.arrow(a[0], a[1], b[0], b[1])


diagram("25-olap-operations", draw, w=12, h=5.4, ymax=45.0)
