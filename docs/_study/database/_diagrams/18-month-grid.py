"""18장 4절: 회원 여섯과 달 여섯을 빠짐없이 짝지은 서른여섯 칸에 주문 수를 채운 모습 (light/dark PNG)."""
from _common import ROW_H, cell, diagram

MONTHS = ["2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]
MEMBER = [("언덕농원", (8, 10)), ("민지네 농장", (7, 9, 10, 12)), ("초록영농조합", (7, 9, 11)),
          ("햇살농협", (9, 12)), ("들꽃마을", ()), ("바람골농장", (11,))]


def draw(d):
    P = d.P
    x0, w, name_w, top = 22, 11, 15, 27.2
    d.text(x0, top + 1.6, "달 6개", size=10.5, ha="left")
    d.text(x0 - name_w, top - ROW_H / 2 - 0.1, "member 6행", size=10.5, ha="left")
    for c, m in enumerate(MONTHS):
        cell(d, x0 + c * w, top - ROW_H, w, m, P["gray"], size=9.5)
    y = top - ROW_H
    for name, months in MEMBER:
        y -= ROW_H
        cell(d, x0 - name_w, y, name_w, name, P["gray"], size=9.5)
        for c, m in enumerate(MONTHS):
            hit = int(m[-2:]) in months
            cell(d, x0 + c * w, y, w, "1" if hit else "0", P["blue"] if hit else P["bg"],
                 color=None if hit else P["dim"])


diagram("18-month-grid", draw, w=9.5, h=2.9, xmax=95, ymax=30.5)
