"""41장 3절: 둘째 줄의 rows는 첫 줄에서 넘어온 행마다 한 번씩 되풀이된다 (light/dark PNG).

위는 12월 단골을 찾는 쿼리, 아래는 40장의 전남 트럭 쿼리의 EXPLAIN 값이다.
"""
from _common import diagram


def lane(d, y, title, passed, note, total):
    P = d.P
    d.text(1, y + 11.6, title, size=11, ha="left")
    d.box(1, y, 23, 9, P["blue"])
    d.text(12.5, y + 4.5, "첫 줄 m\nrows 298,685", size=10.5)
    d.arrow(24.8, y + 4.5, 47.2, y + 4.5, lw=2.2)
    d.text(36, y + 7.0, note, size=10.2)
    d.text(36, y + 2.0, passed, size=10.2)
    d.box(48, y, 23, 9, P["green"])
    d.text(59.5, y + 4.5, "둘째 줄 o\nrows 3", size=10.5)
    d.arrow(71.8, y + 4.5, 78.2, y + 4.5, lw=2.2)
    d.box(79, y, 20, 9, P["bg"], ec=P["accent"], lw=2.4)
    d.text(89, y + 4.5, total, size=10.8)


def draw(d):
    lane(d, 19.0, "12월의 단골", "298,685번", "filtered 100", "모두 90만 행쯤")
    lane(d, 1.2, "전남으로 가는 트럭", "29,869번", "filtered 10", "모두 9만 행쯤")


diagram("41-rows-multiply", draw, w=10, h=3.3, xmax=100, ymax=33)
