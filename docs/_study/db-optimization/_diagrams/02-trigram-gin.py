"""2장: pg_trgm GIN. 검색어를 트라이그램으로 나누고, 조각별 행 목록의 교집합을 구한 뒤 원래 조건으로 다시 확인한다."""
from _common import diagram


def draw(d):
    P = d.P
    # 1. 검색어
    d.box(1.5, 19.0, 15.0, 10.0, P["gray"])
    d.text(9.0, 25.6, "검색 조건", size=9, color=P["dim"])
    d.text(9.0, 22.4, "LIKE '%Watch%'", size=10, weight="bold")

    # 2. 트라이그램
    tri = ["wat", "atc", "tch"]
    lists = {"wat": "2, 5, 9", "atc": "2, 4, 5, 9", "tch": "2, 4, 5, 9"}
    ys = [36.0, 24.0, 12.0]
    d.text(27.0, 45.0, "트라이그램", size=9.5, color=P["dim"])
    d.text(54.0, 45.0, "GIN 인덱스: 조각 → 행 번호 목록", size=9.5, color=P["dim"])
    for t, y in zip(tri, ys):
        d.box(21.0, y - 3.0, 12.0, 6.0, P["purple"])
        d.text(27.0, y, t, size=11, weight="bold")
        d.arrow(17.0, 24.0, 20.6, y, color=P["accent"], lw=1.3)
        d.arrow(33.4, y, 39.6, y, color=P["accent"], lw=1.3)
        d.box(40.0, y - 3.0, 9.0, 6.0, P["chip"])
        d.text(44.5, y, t, size=10)
        d.box(50.0, y - 3.0, 18.0, 6.0, P["blue"])
        d.text(59.0, y, lists[t], size=10)

    # 3. 교집합
    d.box(73.0, 19.0, 12.0, 10.0, P["green"])
    d.text(79.0, 25.6, "교집합", size=9, color=P["dim"])
    d.text(79.0, 22.2, "2, 5, 9", size=11, weight="bold")
    for y in ys:
        d.arrow(68.4, y, 72.6, 24.0, color=P["edge"], lw=1.2)

    # 4. 다시 확인
    d.box(73.0, 2.0, 25.5, 13.0, P["chip"], ec=P["orange"], lw=1.4)
    d.text(85.75, 12.4, "원래 조건으로 다시 확인", size=9.5, weight="bold", color=P["orange"])
    d.text(75.0, 9.0, "2  Apple Watch 4", size=9, ha="left")
    d.text(75.0, 6.4, "5  Batch Watt  (탈락)", size=9, ha="left", color=P["orange"])
    d.text(75.0, 3.8, "9  Sony Watch 5", size=9, ha="left")
    d.arrow(79.0, 18.6, 79.0, 15.4, color=P["orange"], lw=1.4)
    d.text(89.0, 17.0, "Recheck Cond", size=9, color=P["orange"], ha="left")


diagram("02-trigram-gin", draw, w=13, h=5.6, xmax=100, ymax=48)
