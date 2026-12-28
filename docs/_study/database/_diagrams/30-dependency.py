"""30장 4절: 주문서의 함수 종속 다섯. 기본 키 전체, 키의 일부, 키가 아닌 컬럼 가운데 어디서 화살표가 나오는지를 가른다."""
from _common import badge, diagram

H = 4.4  # 컬럼 상자의 높이
NODES = {  # 이름: (왼쪽 x, 가운데 y, 폭, 색). 갈색은 되풀이되는 컬럼이다
    "order_id": (3, 30.5, 13, "blue"), "product_id": (3, 6.5, 13, "blue"),
    "qty": (40, 18.5, 9, "blue"), "price": (51, 18.5, 9, "blue"),
    "member_id": (40, 30.5, 13, "brown"), "member_name": (65, 34.2, 15, "brown"), "region": (65, 26.8, 12, "brown"),
    "courier": (87, 26.8, 12, "brown"),
    "product_name": (40, 6.5, 15, "brown"), "kind": (57, 6.5, 9, "brown"),
}


def draw(d):
    P = d.P
    d.box(1, 2.6, 17, 33.0, P["bg"], ec=P["accent"], lw=1.6)  # 기본 키를 묶는 테두리
    d.text(9.5, 37.6, "기본 키", size=10.5, color=P["accent"])
    for name, (x, y, w, color) in NODES.items():
        d.box(x, y - H / 2, w, H, P[color], lw=1.2)
        d.text(x + w / 2, y - 0.1, name, size=10.5)

    def right(name):
        x, y, w, _ = NODES[name]
        return x + w, y

    for a, b, n, color in (("order_id", "member_id", 1, "orange"), ("product_id", "product_name", 4, "orange")):
        d.arrow(right(a)[0] + 0.3, right(a)[1], NODES[b][0] - 0.3, NODES[b][1], color=P[color], lw=2.0)
        badge(d, 21.5, NODES[b][1], n)
    d.arrow(18.3, 18.5, NODES["qty"][0] - 0.3, 18.5, lw=2.4)
    badge(d, 21.5, 18.5, 5)

    fx, fy = right("member_id")
    d.ax.plot([fx + 0.4, fx + 3.4], [fy, fy], color=P["violet"], lw=2.0, zorder=4)
    for b in ("member_name", "region"):
        d.arrow(fx + 2.6, fy, NODES[b][0] - 0.3, NODES[b][1], color=P["violet"], lw=2.0)
    badge(d, fx + 3.2, fy, 2)
    rx, ry = right("region")
    d.arrow(rx + 0.3, ry, NODES["courier"][0] - 0.3, ry, color=P["violet"], lw=2.0)
    badge(d, rx + 3.2, ry, 3)

    d.text(30.5, 32.6, "부분 함수 종속", size=10, color=P["orange"])
    d.text(30.5, 20.6, "완전 함수 종속", size=10, color=P["accent"])
    d.text(30.5, 8.6, "부분 함수 종속", size=10, color=P["orange"])
    d.text(82, 21.8, "이행 함수 종속", size=10, color=P["violet"])


diagram("30-dependency", draw, w=10, h=3.95, xmax=100, ymax=39.5)
