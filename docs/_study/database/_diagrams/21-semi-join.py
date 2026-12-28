"""21장 1절: 회원마다 주문을 찾아보다가 첫 짝에서 멈추고, 짝이 있는 회원만 한 행씩 남는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import badge, diagram, table

ORDERS = [("1041", "언덕농원", ["20408", "20413"]),
          ("1042", "민지네 농장", ["20406", "20410", "20414", "20418"]),
          ("1043", "초록영농조합", ["20407", "20411", "20415"]),
          ("1044", "햇살농협", ["20409", "20412", "20417"]),
          ("1045", "들꽃마을", []),
          ("1046", "바람골농장", ["20416"])]


def draw(d):
    P = d.P
    top = 28.0
    ys = table(d, 1, top, "member m", ("id", "name"), [(no, name) for no, name, _ in ORDERS], (8, 15))
    d.text(38, top + 1.4, "그 회원의 orders", size=10.5, ha="left")
    ry = table(d, 86, top, "EXISTS", ("결과",), [("남는다",) if ids else ("빠진다",) for _, _, ids in ORDERS],
               (12,), dim=[i for i, o in enumerate(ORDERS) if not o[2]])
    w, gap = 8.6, 1.0
    for n, ((_, _, ids), y) in enumerate(zip(ORDERS, ys)):
        if not ids:
            d.ax.plot([26, 37.4], [y, y], color=P["edge"], lw=1.2, ls=(0, (3, 3)), zorder=1)
            d.text(38, y - 0.1, "하나도 없다", size=10, color=P["dim"], ha="left")
        else:
            d.arrow(25.6, y, 37.7, y, lw=1.7)
        badge(d, 26, y, n + 1)
        for i, s in enumerate(ids):
            first = i == 0
            d.ax.add_patch(Rectangle((38 + i * (w + gap), y - 1.45), w, 2.9, facecolor=P["blue" if first else "bg"],
                                     edgecolor=P["accent" if first else "edge"], lw=1.8 if first else 1.0,
                                     ls="-" if first else (0, (3, 3)), zorder=2))
            d.text(38 + i * (w + gap) + w / 2, y - 0.1, s, size=9.5, color=None if first else P["dim"])
        end = 38 + max(len(ids), 1.4) * (w + gap)
        d.arrow(end + 0.3, y, 85.7, ry[n], lw=1.1, color=P["edge"])


diagram("21-semi-join", draw, w=10, h=3.1, xmax=100, ymax=31)
