"""11장 2절: 같은 세 조건을 괄호 없이 이은 것과 괄호로 묶은 것이 상품마다 어떻게 갈리는지 (light/dark PNG)."""
from _common import ROW_H, cell, diagram

ROWS = [("토마토 모종", "모종", 480), ("고추 모종", "모종", 300), ("상추 모종", "모종", 650), ("딸기 모종", "모종", 40),
        ("퇴비 20kg", "비료", 120), ("요소 비료 20kg", "비료", 35), ("모종삽", "도구", 80), ("물뿌리개", "도구", 0)]
COLS = [("name", 1, 16), ("모종인가", 17, 11), ("비료인가", 28, 11), ("재고 < 100", 39, 12)]
OUT = [(54, 21.5, "괄호 없이", "모종 OR (비료 AND 재고 < 100)"), (77.5, 21.5, "괄호로 묶어", "(모종 OR 비료) AND 재고 < 100")]


def draw(d):
    P, top = d.P, 34.0
    y = top - ROW_H
    for name, x, w in COLS:
        cell(d, x, y, w, name, P["gray"], size=9.5)
    for x, w, title, expr in OUT:
        d.text(x + w / 2, top + 4.6, title, size=10.5)
        d.text(x + w / 2, top + 1.6, expr, size=9, color=P["dim"])
        cell(d, x, y, w, "결과에", P["gray"], size=9.5)

    for name, kind, stock in ROWS:
        y -= ROW_H
        a, b, c = kind == "모종", kind == "비료", stock < 100
        cell(d, 1, y, 16, name, P["blue"])
        for (_, x, w), ok in zip(COLS[1:], (a, b, c)):
            cell(d, x, y, w, "참" if ok else "거짓", P["blue" if ok else "bg"], color=None if ok else P["dim"])
        want = (a or b) and c
        for (x, w, _, _), ok in zip(OUT, (a or (b and c), want)):
            wrong = ok and not want
            cell(d, x, y, w, "나온다" if ok else "빠진다", P["blue" if ok else "bg"],
                 color=P["orange"] if wrong else (None if ok else P["dim"]))


diagram("11-and-or", draw, w=10, h=4.0, xmax=100, ymax=40)
