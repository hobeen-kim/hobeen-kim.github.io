"""68장 2절: 다시 그린 가게의 ERD. 처음부터 있던 넷은 회색, 이 스터디를 지나며 더한 일곱은 파랑 (light/dark PNG)."""
from importlib import import_module

from _common import diagram

erd = import_module("28-crows-foot")


def draw(d):
    P = d.P
    # 왼쪽: 지역, 회원, 적립금
    region = erd.entity(d, 1, 59, 18, "지역", ("맡은 택배사",))
    member_top = 42
    member = erd.entity(d, 1, member_top, 18, "회원", ("이메일", "비밀번호 해시"), fill="gray")
    point_top = 21.5
    point = erd.entity(d, 1, point_top, 18, "적립금", ("잔액",))
    # 가운데: 결제, 주문, 적립금 기록
    pay = erd.entity(d, 40, 59, 20, "결제", ("오간 돈, 때",))
    order_top = 42
    order = erd.entity(d, 38, order_top, 24, "주문",
                       ("밖에 보일 번호", "멱등 키", "상태", "배송지, 나른 택배사", "쓴 적립금"), fill="gray")
    log_top = 11.6
    erd.entity(d, 40, log_top, 20, "적립금 기록", ("오간 적립금, 때", "대여 번호"))
    # 오른쪽: 주문 상품, 상품, 앞으로의 값
    item_top = 45.5
    item = erd.entity(d, 79, item_top, 20, "주문 상품", ("수량", "팔린 값"), fill="gray")
    product_top = 25.5
    product = erd.entity(d, 79, product_top, 20, "상품", ("지금 값, 재고",), fill="gray")
    erd.entity(d, 79, 8.4, 20, "앞으로의 값", ("시작일, 값",))
    # 선이 없는 둘
    erd.entity(d, 66, 59, 15.5, "보낼 소식")
    erd.entity(d, 83.5, 59, 15.5, "달별 매출")

    erd.rel(d, [(10, region), (10, member_top)], "zero_one", "zero_many")
    erd.rel(d, [(10, member), (10, point_top)], "one", "zero_one")
    erd.rel(d, [(19, 34.5), (38, 34.5)], "one", "zero_many")
    erd.rel(d, [(50, order_top), (50, pay)], "one", "zero_many")
    erd.rel(d, [(50, order), (50, log_top)], "zero_one", "zero_many")  # 대여에 쓴 기록에는 주문이 없다
    erd.rel(d, [(10, point), (10, 7.4), (40, 7.4)], "one", "zero_many")
    erd.rel(d, [(62, 38.2), (79, 38.2)], "one", "one_many")
    erd.rel(d, [(89, product_top), (89, item)], "one", "zero_many")
    erd.rel(d, [(89, product), (89, 8.4)], "one", "zero_many")

    for x, s, fill in ((1, "처음부터 있던 것", "gray"), (21, "지나오며 더한 것", "blue")):
        d.box(x + 0.2, 1.0, 2.4, 2.0, P[fill], lw=1.0, r=0.01)
        d.text(x + 3.8, 1.9, s, size=9, color=P["dim"], ha="left")


diagram("68-erd", draw, w=10, h=6, xmax=100, ymax=60)
