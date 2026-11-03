"""16장: 일반 보조 인덱스 조회(인덱스 → PK로 테이블 재탐색)와 커버링 인덱스 조회(인덱스에서 끝) 비교."""
from _common import diagram


def draw(d):
    P = d.P
    A, O = P["accent"], P["orange"]
    ys = [30, 18.5, 7]          # 칸 아래쪽 y (위에서부터)
    chh = 9

    # 질의
    d.box(27, 50.5, 66, 6.5, P["purple"])
    d.text(60, 53.75, "SELECT amount FROM orders WHERE customer_id = 100", size=10.5, weight="bold")

    # ---------- 왼쪽: 일반 인덱스 ----------
    d.text(15, 45.2, "인덱스 (customer_id)", size=10, weight="bold")
    d.box(3, 4.5, 24, 37.5, P["gray"], alpha=0.85)
    for y, pk in zip(ys, ["id=100", "id=10100", "id=20100"]):
        d.box(5, y, 20, chh, P["blue"], ec=A, lw=1.8)
        d.text(15, y + 6.2, "customer_id=100", size=8)
        d.text(15, y + 2.8, pk, size=8.8, weight="bold")

    d.text(47, 45.2, "테이블 (클러스터드 인덱스)", size=10, weight="bold")
    d.box(35, 4.5, 24, 37.5, P["green"], alpha=0.55)
    for y, (pk, amt) in zip(ys, [("id=100", "amount=62073"), ("id=10100", "amount=17895"),
                                  ("id=20100", "amount=82065")]):
        d.box(37, y, 20, chh, P["green"], ec=O, lw=1.8)
        d.text(47, y + 6.2, pk, size=8.8, weight="bold")
        d.text(47, y + 2.8, amt, size=8)
        d.arrow(25.3, y + chh / 2, 36.7, y + chh / 2, color=O, lw=2)
    d.text(31, 1.6, "행마다 PK로 테이블을 다시 찾는다", size=9.6, color=O, weight="bold")
    d.arrow(45, 50.2, 20, 47.2, color=A, lw=1.6)

    # ---------- 오른쪽: 커버링 인덱스 ----------
    d.text(79, 45.2, "인덱스 (customer_id, amount)", size=10, weight="bold")
    d.box(66, 4.5, 26, 37.5, P["gray"], alpha=0.85)
    for y, (amt, pk) in zip(ys, [("17895", "id=10100"), ("62073", "id=100"), ("82065", "id=20100")]):
        d.box(68, y, 22, chh, P["blue"], ec=A, lw=1.8)
        d.text(79, y + 6.9, "customer_id=100", size=7.6)
        d.text(79, y + 4.3, f"amount={amt}", size=8.6, weight="bold", color=A)
        d.text(79, y + 1.7, pk, size=7.4, color=P["dim"])

    d.box(98, 17, 20, 13, P["bg"], ec=P["edge"], lw=1.0)
    d.text(108, 25.3, "테이블은", size=10, color=A, weight="bold")
    d.text(108, 21.7, "읽지 않는다", size=10, color=A, weight="bold")
    d.text(108, 13.5, "Extra: Using index", size=8.6, color=P["dim"])
    d.text(92, 1.6, "인덱스만 읽고 끝난다", size=9.6, color=A, weight="bold")
    d.arrow(75, 50.2, 84, 47.2, color=A, lw=1.6)


diagram("16-covering", draw, w=12, h=5.8, xmax=120, ymax=58)
