"""16장 1절: 회원 여섯 행을 놓고 COUNT(*), COUNT(email), COUNT(DISTINCT region)이 저마다 세는 행 (light/dark PNG)."""
from _common import ROW_H, cell, diagram, table

ROWS = [("언덕농원", "강원", "hill@…"), ("민지네 농장", "전북", "minji@…"), ("초록영농조합", "충남", "order@…"),
        ("햇살농협", "경남", "buy@…"), ("들꽃마을", "전북", "NULL"), ("바람골농장", "NULL", "wind@…")]
# 열마다 (제목, 폭, 행마다 세는가). 글자가 들어 있으면 세지 않은 까닭이다
COLS = [("COUNT(*)", 12, [1, 1, 1, 1, 1, 1]),
        ("COUNT(email)", 15, [1, 1, 1, 1, "NULL", 1]),
        ("COUNT(DISTINCT region)", 25, [1, 1, 1, 1, "전북은 이미 셌다", "NULL"])]


def draw(d):
    P, top = d.P, 30.6
    nulls = {(r, c): "bg" for r, row in enumerate(ROWS) for c, v in enumerate(row) if v == "NULL"}
    ys = table(d, 1, top, "member", ("name", "region", "email"), ROWS, (16, 9, 11), marks=nulls)
    x = 44
    for title, w, hits in COLS:
        cell(d, x, top - ROW_H, w, title, P["gray"], size=9.5)
        for y, hit in zip(ys, hits):
            if hit == 1:
                d.ax.plot([x + w / 2], [y], marker="o", ms=8, color=P["accent"], zorder=5)
            else:
                d.text(x + w / 2, y - 0.1, hit, size=9, color=P["dim"])
        cell(d, x, top - ROW_H * 8 - 0.8, w, str(sum(1 for h in hits if h == 1)), P["blue"], size=11)
        x += w + 1.2
    d.text(42.6, top - ROW_H * 7.5 - 0.9, "센 수", size=9.5, color=P["dim"], ha="right")


diagram("16-count-null", draw, w=10, h=3.35, xmax=100, ymax=33.5)
