"""42장 1절: 트럭 쿼리의 EXPLAIN ANALYZE 트리를 안쪽 단계부터 읽는 차례 (light/dark PNG).

행의 수는 실제로 돌린 값이고, 되풀이한 단계는 한 번에 나온 평균이다.
"""
from _common import badge, diagram


def step(d, n, x, y, w, name, rows, fill, hot=False):
    P = d.P
    d.box(x, y, w, 8.2, P[fill], ec=P["accent"] if hot else None, lw=2.4 if hot else 1.3)
    d.text(x + w / 2, y + 5.5, name, size=10.5)
    d.text(x + w / 2, y + 2.5, rows, size=9.8)
    badge(d, x, y + 8.2, n)


def draw(d):
    P = d.P
    step(d, 5, 31, 30, 38, "Nested loop inner join", "1,507행", "purple")
    step(d, 2, 3, 15.8, 38, "Filter: 전남만 남긴다", "90,024행", "gray")
    step(d, 1, 3, 1.6, 38, "Table scan on m", "300,000행", "blue")
    step(d, 4, 59, 15.8, 38, "Filter: 결제된 것만 남긴다", "한 번에 0.0167행", "gray")
    step(d, 3, 59, 1.6, 38, "Index lookup on o", "한 번에 3.36행", "green")
    d.arrow(22, 10.2, 22, 15.2)
    d.arrow(78, 10.2, 78, 15.2)
    d.arrow(26, 24.4, 40, 29.4)
    d.arrow(74, 24.4, 60, 29.4)
    # 회원 하나마다 오른쪽을 한 번씩
    d.arrow(41.6, 19.9, 58.4, 19.9, color=P["orange"], ls="--")
    d.text(50, 22.3, "회원마다", size=9.8)
    d.text(50, 17.4, "90,024번", size=9.8)


diagram("42-tree-order", draw, w=10, h=4.0, xmax=100, ymax=40)
