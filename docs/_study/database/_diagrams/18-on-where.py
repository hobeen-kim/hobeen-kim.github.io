"""18장 1절: 같은 조건을 WHERE에 두면 이은 행을 거르고, ON에 두면 짝을 고르는 모습 (light/dark PNG)."""
from _common import ROW_H, diagram, table

JOINED = [("언덕농원", "20408", "8월 4일", "거짓"), ("언덕농원", "20413", "10월 7일", "거짓"),
          ("햇살농협", "20409", "8월 19일", "거짓"), ("햇살농협", "20412", "9월 28일", "거짓"),
          ("햇살농협", "20417", "12월 8일", "참"), ("들꽃마을", "NULL", "NULL", "모름")]
KEPT = 4


def draw(d):
    P = d.P
    top = 27.6
    d.text(1, top + 5.6, "조건을 WHERE에 두면", size=11.5, weight="bold", ha="left")
    ys = table(d, 1, top, "이은 결과", ("name", "id", "ordered_at", "12월인가"), JOINED, (11, 8, 11, 10),
               dim=[i for i in range(len(JOINED)) if i != KEPT])
    y = ys[KEPT]
    d.arrow(41.6, y, 47.6, y, lw=1.7)
    table(d, 48, y + 1.5 * ROW_H, "거른 결과", ("name", "id"), [("햇살농협", "20417")], (11, 8))

    d.ax.plot([72.5, 72.5], [1.5, top + 6.6], color=P["edge"], lw=1.0, ls=(0, (3, 3)), zorder=1)
    d.text(78, top + 5.6, "조건을 ON에 두면", size=11.5, weight="bold", ha="left")
    table(d, 78, top, "이은 결과", ("name", "id"),
          [("언덕농원", "NULL"), ("햇살농협", "20417"), ("들꽃마을", "NULL")], (11, 8),
          marks={(0, 1): "bg", (2, 1): "bg"})


diagram("18-on-where", draw, w=10, h=3.5, xmax=100, ymax=35)
