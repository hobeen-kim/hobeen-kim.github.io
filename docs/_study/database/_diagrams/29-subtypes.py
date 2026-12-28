"""29장 4절: 갈래가 셋인 상품을 테이블로 옮기는 세 방법. 점선 칸은 NULL이다 (light/dark PNG)."""
from _common import ROW_H, cell, diagram

ITEMS = [("1", "토마토 모종"), ("6", "요소 비료"), ("7", "모종삽")]
OWN = [("plant_month", "5"), ("weight_kg", "20"), ("material", "철")]
NAMES = ["seedling", "fertilizer", "tool"]


def grid(d, x, top, title, head, rows, widths):
    P = d.P
    d.text(x, top + 1.4, title, size=10, ha="left")
    for r, row in enumerate([head] + rows):
        cx, y = x, top - ROW_H * (r + 1)
        for w, s in zip(widths, row):
            if r == 0:
                cell(d, cx, y, w, s, P["gray"], size=9)
            elif s is None:
                cell(d, cx, y, w, "NULL", P["bg"], color=P["dim"], size=8.5, ls=(0, (3, 3)))
            else:
                cell(d, cx, y, w, s, P["blue"], size=9.5)
            cx += w


def draw(d):
    P = d.P

    def head(n, y, s):
        d.text(1, y, f"{n}. {s}", size=11, ha="left", color=P["accent"])

    # 1 한 테이블에 모두
    head(1, 57.6, "한 테이블에 모두")
    grid(d, 1, 52.8, "product", ("id", "name", "kind") + tuple(k for k, _ in OWN),
         [(i, n, k) + tuple(v if j == r else None for j, (_, v) in enumerate(OWN))
          for r, ((i, n), k) in enumerate(zip(ITEMS, ("모종", "비료", "도구")))], (6, 15, 9, 13, 12, 11))

    # 2 공통과 갈래로
    head(2, 34.9, "공통은 한곳에, 갈래마다 자식 테이블")
    grid(d, 1, 30.1, "product", ("id", "name", "kind"), [(i, n, k) for (i, n), k in zip(ITEMS, ("모종", "비료", "도구"))], (6, 15, 9))
    for j, ((key, v), t) in enumerate(zip(OWN, NAMES)):
        grid(d, 37 + j * 21.5, 30.1, t, ("product_id", key), [(ITEMS[j][0], v)], (9, 10.5))

    # 3 갈래마다 온전한 테이블
    head(3, 12.2, "갈래마다 온전한 테이블")
    for j, ((key, v), t) in enumerate(zip(OWN, NAMES)):
        grid(d, 1 + j * 33.5, 7.4, t, ("id", "name", key), [(ITEMS[j][0], ITEMS[j][1], v)], (6, 13, 11.5))


diagram("29-subtypes", draw, w=10, h=5.95, xmax=100, ymax=59.5)
