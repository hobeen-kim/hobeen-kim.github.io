"""32장 4절: 재배 상담에서 하는 일과 테이블을 맞댄 CRUD 매트릭스. 아래 줄은 세로로 읽어 찾은 빈자리다."""
from _common import ROW_H, cell, diagram

TABLES = [("crop", 11), ("advisor", 12), ("assignment", 14), ("consult", 15), ("consult_photo", 16)]
WORK = [("회원이 상담을 남긴다", ("R", "", "R", "C", "C")),
        ("상담사가 답할 상담을 본다", ("R", "", "R", "R", "R")),
        ("상담사가 답을 단다", ("", "", "", "U", "")),
        ("회원이 자기 상담을 본다", ("R", "", "", "R", "R"))]
MISSING = ("C 없음", "모두 없음", "C 없음", "감추는 U 없음", "")
X0, W0 = 1, 30


def draw(d):
    P, y = d.P, 21.4 - ROW_H
    cell(d, X0, y, W0, "하는 일", P["gray"], size=9.5)
    x = X0 + W0
    for name, w in TABLES:
        cell(d, x, y, w, name, P["gray"], size=9.5)
        x += w
    for work, marks in WORK:
        y -= ROW_H
        cell(d, X0, y, W0, work, P["gray"], size=10)
        x = X0 + W0
        for (_, w), mark in zip(TABLES, marks):
            cell(d, x, y, w, mark, P["blue"] if mark else P["bg"], size=11)
            x += w
    x = X0 + W0
    y -= 2.4
    d.text(X0 + W0 - 1.5, y, "세로로 읽어 찾은 빈자리", size=9.5, color=P["dim"], ha="right")
    for (_, w), miss in zip(TABLES, MISSING):
        d.text(x + w / 2, y, miss, size=9.5, color=P["orange"])
        x += w


diagram("32-crud-matrix", draw, w=10, h=2.25, xmax=100, ymax=22.5)
