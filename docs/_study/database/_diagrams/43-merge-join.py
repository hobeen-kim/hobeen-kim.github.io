"""43장 3절: 회원과 주문을 모두 회원 번호의 차례로 놓고 두 손가락으로 나란히 짚어 내려가는 정렬 병합 (light/dark PNG).

작은 가게 shop의 회원 1043~1046번과 그 주문 일곱 건이다. 짝이 없는 들꽃마을은 흐리게 그렸다.
"""
from _common import ROW_H, diagram, table

TOP = 30.4
MEMBER = [("1043", "초록영농조합"), ("1044", "햇살농협"), ("1045", "들꽃마을"), ("1046", "바람골농장")]
ORDERS = [("1043", "20407"), ("1043", "20411"), ("1043", "20415"), ("1044", "20409"),
          ("1044", "20412"), ("1044", "20417"), ("1046", "20416")]


def draw(d):
    P = d.P
    my = table(d, 21, TOP, "member", ("id", "name"), MEMBER, (8, 15), dim=[2])
    oy = table(d, 63, TOP, "orders", ("member_id", "id"), ORDERS, (10, 8))
    at = {no: my[i] for i, (no, _) in enumerate(MEMBER)}
    for i, (no, _) in enumerate(ORDERS):
        d.ax.plot([44.2, 62.8], [at[no], oy[i]], color=P["accent"], lw=1.8, zorder=4)
        d.ax.plot([44.2, 62.8], [at[no], oy[i]], ls="", marker="o", ms=4.2, color=P["accent"], zorder=5)
    d.arrow(17.4, my[0] + ROW_H * 0.4, 17.4, my[-1] - ROW_H * 0.6, lw=2.4)
    d.arrow(84.6, oy[0] + ROW_H * 0.4, 84.6, oy[-1] - ROW_H * 0.6, lw=2.4)


diagram("43-merge-join", draw, w=10, h=3.35, xmax=100, ymax=33.5)
