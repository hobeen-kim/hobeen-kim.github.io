"""14장: 풀 테이블 스캔. 모든 페이지를 처음부터 끝까지 읽는다 (light/dark PNG)."""
from _common import diagram

# 페이지마다 행 4개, True = 조건(status = 'DONE')에 맞는 행
PAGES = [
    ("페이지 1", [False, True, False, False]),
    ("페이지 2", [False, False, False, True]),
    ("페이지 3", [True, False, False, False]),
    ("페이지 N", [False, False, True, False]),
]


def page(d, x, label, rows):
    P = d.P
    d.box(x, 6, 11, 17, P["blue"])
    d.text(x + 5.5, 25.2, label, size=10)
    for i, hit in enumerate(rows):
        y = 19.2 - i * 3.6
        d.box(x + 1.2, y, 8.6, 2.5, P["green"] if hit else P["chip"],
              ec=P["accent"] if hit else None, lw=1.8 if hit else 0.8, r=0.006)


def draw(d):
    P = d.P
    d.box(1, 9, 17, 11, P["gray"])
    d.text(9.5, 14.5, "SELECT * FROM t\nWHERE status = 'DONE'", size=9.5)
    d.arrow(18.5, 14.5, 21, 14.5)

    xs = [21.5, 35.5, 49.5, 69]
    for (label, rows), x in zip(PAGES, xs):
        page(d, x, label, rows)
    d.arrow(33, 14.5, 35, 14.5)
    d.arrow(47, 14.5, 49, 14.5)
    d.arrow(61, 14.5, 62.6, 14.5)
    d.text(65.2, 14.5, "...", size=13, color=P["dim"])
    d.arrow(66.8, 14.5, 68.6, 14.5)
    d.arrow(80.5, 14.5, 83, 14.5)

    d.box(83.5, 9, 15.5, 11, P["green"])
    d.text(91.25, 14.5, "조건 일치\n행 반환", size=10)

    # 처음부터 끝까지
    d.arrow(22, 28.5, 79.5, 28.5, color=P["orange"], lw=1.6)
    d.text(50.75, 30.6, "처음부터 끝까지 순서대로", size=9.5, color=P["orange"])


diagram("14-full-table-scan", draw, w=12, h=3.9, xmax=100, ymax=33)
