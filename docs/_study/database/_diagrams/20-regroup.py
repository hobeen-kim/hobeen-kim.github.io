"""20장 3절: 주문 열두 건을 회원마다 묶어 다섯 행을 만들고, 그 다섯 행을 횟수마다 다시 묶어 네 행이 되는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import badge, diagram, table

ORDERS = [("1041", ["20408", "20413"]),
          ("1042", ["20406", "20410", "20414", "20418"]),
          ("1043", ["20407", "20411", "20415"]),
          ("1044", ["20412", "20417"]),
          ("1046", ["20416"])]
RESULT = [("1", "1"), ("2", "2"), ("3", "1"), ("4", "1")]


def draw(d):
    P = d.P
    top = 24.6
    # 왼쪽: 회원마다 모은 주문
    d.text(1, top + 1.4, "orders (취소된 주문은 뺐다)", size=10.5, ha="left")
    w, gap = 8.2, 0.6
    counts = [(no, str(len(ids))) for no, ids in ORDERS]
    ys = table(d, 45.5, top, "괄호 안의 결과 t", ("member_id", "order_count"), counts, (11, 12))
    for (no, ids), y in zip(ORDERS, ys):
        for i, s in enumerate(ids):
            d.ax.add_patch(Rectangle((1 + i * (w + gap), y - 1.45), w, 2.9, facecolor=P["blue"],
                                     edgecolor=P["edge"], lw=1.0, zorder=2))
            d.text(1 + i * (w + gap) + w / 2, y - 0.1, s, size=9.5)
        end = 1 + len(ids) * (w + gap)
        d.arrow(end + 0.2, y, 45.2, y, lw=1.3, color=P["edge"])
    # 오른쪽: 횟수마다 다시 묶은 결과
    ry = table(d, 77, top, "결과", ("order_count", "member_count"), RESULT, (10.5, 11.5))
    at = {c: ry[i] for i, (c, _) in enumerate(RESULT)}
    for (_, c), y in zip(counts, ys):
        d.arrow(68.8, y, 76.7, at[c], lw=1.7)
    badge(d, 40.5, top + 1.5, 1)
    badge(d, 72.7, top + 1.5, 2)


diagram("20-regroup", draw, w=10, h=2.75, xmax=100, ymax=27.5)
