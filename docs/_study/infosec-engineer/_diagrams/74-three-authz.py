"""CH74 2절 요청 넷이 기능, 객체, 속성의 세 물음을 지나가는 모습 (light/dark PNG)."""
from _common import diagram

GATES = [("이 일을 해도 되나", "기능"), ("이 주문의 주인인가", "객체"), ("이 칸을 바꿔도 되나", "속성")]
ROWS = [
    ("DELETE /v1/orders/20419", 0, "막힘: API5"),
    ("GET /v1/orders/20419", 1, "막힘: API1"),
    ("PATCH /v1/orders/20418\n결제 상태를 바꾼다", 2, "막힘: API3"),
    ("PATCH /v1/orders/20418\n배송 메모를 바꾼다", 3, ""),
]


def draw(d):
    P = d.P
    xs, w = [36, 58, 80], 19
    for x, (ask, name) in zip(xs, GATES):
        d.box(x, 37.5, w, 9, P["purple"])
        d.text(x + w / 2, 43.8, name, size=12.5, weight="bold")
        d.text(x + w / 2, 40.0, ask, size=11)
    for i, (req, stop, why) in enumerate(ROWS):
        y = 28 - i * 9
        d.box(1, y, 29, 7, P["brown"] if stop < 3 else P["gray"])
        d.text(15.5, y + 3.5, req, size=10.5)
        prev = 30
        for g, x in enumerate(xs):
            if g > stop:
                break
            bad = g == stop
            d.arrow(prev + 0.4, y + 3.5, x - 0.4, y + 3.5, color=P["orange"] if stop < 3 else None, lw=1.6)
            d.box(x, y, w, 7, P["chip"], ec=P["accent"] if bad or (stop == 3 and g == 2) else None, lw=2.2 if bad else 1.3)
            d.text(x + w / 2, y + 3.5, why if bad else "통과", size=11.5, weight="bold" if bad else "normal")
            prev = x + w


diagram("74-three-authz", draw, w=12, h=5.4, ymax=48)
