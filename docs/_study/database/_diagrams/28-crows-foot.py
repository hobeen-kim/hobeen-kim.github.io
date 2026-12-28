"""28장 5절: 까마귀발 기호 하나를 크게 그린 모습과, 가게의 관계 넷에 붙는 기호 (light/dark PNG).

선 끝의 기호를 그리는 crow_end와 rel은 28-design-stages.py, 28-erd.py, 29-key-growth.py가 가져다 쓴다.
축 한 단위는 0.1인치다.
"""
from matplotlib.patches import Circle, Rectangle

from _common import diagram


def crow_end(d, x, y, dx, dy, kind, k=1.0, lw=1.6):
    """상자 테두리의 점 (x, y)에 기호를 그린다. (dx, dy)는 상자에서 바깥을 향하는 단위 벡터, k는 배율이다.

    kind: one 꼭 하나, zero_one 없거나 하나, one_many 하나 이상, zero_many 0 이상.
    상자에 가까운 기호가 최대(세로줄 1, 벌어진 발 여럿), 먼 기호가 최소(세로줄 1, 동그라미 0)다.
    """
    P, c, w = d.P, d.P["text"], 1.35 * k
    px, py = -dy, dx

    def bar(t):
        cx, cy = x + dx * t, y + dy * t
        d.ax.plot([cx - px * w, cx + px * w], [cy - py * w, cy + py * w], color=c, lw=lw, zorder=6,
                  solid_capstyle="butt")

    if kind.endswith("many"):
        tip = 2.4 * k
        for s in (-1, 0, 1):
            d.ax.plot([x + dx * tip, x + px * w * s], [y + dy * tip, y + py * w * s], color=c, lw=lw, zorder=6)
        far = 3.2 * k
    else:
        bar(1.1 * k)
        far = 2.1 * k
    if kind.startswith("one"):
        bar(far)
        return far
    r = 0.8 * k
    d.ax.add_patch(Circle((x + dx * (far + r * 0.7), y + dy * (far + r * 0.7)), r, facecolor=P["bg"], edgecolor=c,
                          lw=lw, zorder=7))
    return far + r * 0.7


def rel(d, points, a, b, ls="-", lw=1.5):
    """꺾은선 points의 양 끝에 기호 a와 b를 붙인다. None이면 붙이지 않는다."""
    d.ax.plot(*zip(*points), color=d.P["text"], lw=lw, ls=ls, zorder=4, solid_joinstyle="miter")
    for kind, (x, y), (nx, ny) in ((a, points[0], points[1]), (b, points[-1], points[-2])):
        if kind:
            size = abs(nx - x) + abs(ny - y)
            crow_end(d, x, y, (nx - x) / size, (ny - y) / size, kind)


def entity(d, x, top, w, name, rows=(), fill="blue", hh=4.2, rh=3.3, size=10.5):
    """이름 칸 아래에 속성을 적은 상자. 아래 y를 돌려준다."""
    P = d.P
    d.ax.add_patch(Rectangle((x, top - hh), w, hh, facecolor=P[fill], edgecolor=P["edge"], lw=1.2, zorder=3))
    d.text(x + w / 2, top - hh / 2 - 0.1, name, size=size)
    y = top - hh
    for s in rows:
        y -= rh
        d.ax.add_patch(Rectangle((x, y), w, rh, facecolor=P["bg"], edgecolor=P["edge"], lw=1.0, zorder=3))
        d.text(x + 1.3, y + rh / 2 - 0.1, s, size=size - 1, ha="left")
    return y


ROWS = [("주문", "회원", "one", "주문 하나에 회원은 꼭 하나"),
        ("직원", "부서", "zero_one", "직원 하나에 부서는 없거나 하나"),
        ("회원", "주문", "zero_many", "회원 하나에 주문은 0 이상"),
        ("주문", "주문 상품", "one_many", "주문 하나에 주문 상품은 하나 이상")]


def draw(d):
    P, ax = d.P, d.ax
    # 왼쪽: 셋째 줄의 끝을 크게
    y = 15.2
    entity(d, 25.5, y + 4, 9.5, "주문", hh=8, size=11)
    ax.plot([1.5, 25.5], [y, y], color=P["text"], lw=2.2, zorder=4)
    far = crow_end(d, 25.5, y, -1, 0, "zero_many", k=2.5, lw=2.2)
    for x, s, up in ((25.5 - far, "먼 기호: 0부터", True), (22.6, "가까운 기호: 여럿까지", False)):
        to = y + (2.6 if up else -3.9)
        end = y + (7.4 if up else -8.2)
        ax.plot([x, x], [to, end], color=P["accent"], lw=1.2, zorder=3)
        d.text(x, end + (1.5 if up else -1.6), s, size=10, color=P["accent"])
    ax.plot([39.5, 39.5], [1.5, 28.8], color=P["edge"], lw=1.0, ls=":", zorder=1)

    # 오른쪽: 가게의 관계 넷
    for i, (left, right, kind, s) in enumerate(ROWS):
        cy = 26.2 - i * 7.3
        entity(d, 43, cy + 2, 8, left, fill="gray", hh=4, size=10)
        entity(d, 62, cy + 2, 10, right, hh=4, size=10)
        rel(d, [(51, cy), (62, cy)], None, kind)
        d.text(73.6, cy - 0.1, s, size=9.8, ha="left")


if __name__ == "__main__":
    diagram("28-crows-foot", draw, w=10, h=3.05, xmax=100, ymax=30.5)
