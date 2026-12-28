"""28장 5절: 재배 상담의 ERD. 이미 있는 회원과 직원은 회색, 새로 만드는 다섯은 파랑 (light/dark PNG)."""
from importlib import import_module

from _common import diagram

erd = import_module("28-crows-foot")


def draw(d):
    P = d.P
    top = 49.5
    # 엔터티
    erd.entity(d, 1, top, 18, "회원", fill="gray")
    pick = erd.entity(d, 39, top, 22, "배정")
    crop = erd.entity(d, 81, top, 18, "작물", ("이름",))
    adv_top = 32
    adv = erd.entity(d, 81, adv_top, 18, "상담사")
    ask_top = 26.5
    erd.entity(d, 39, ask_top, 22, "상담", ("물은 때", "내용", "답한 때", "답"))
    erd.entity(d, 1, ask_top - 5, 18, "사진", ("순서", "파일 이름"))
    erd.entity(d, 81, 15.5, 18, "직원", fill="gray")

    # 관계
    y = top - 2.1
    erd.rel(d, [(19, y), (39, y)], "one", "zero_many")
    d.text(28.5, y + 2, "묻는다", size=9.5, color=P["dim"])
    erd.rel(d, [(81, y), (61, y)], "one", "zero_many")
    erd.rel(d, [(90, crop), (90, adv_top)], "one", "zero_many")
    d.text(91.8, (crop + adv_top) / 2, "맡는다", size=9.5, color=P["dim"], ha="left")
    ya = adv_top - 2.1
    erd.rel(d, [(81, ya), (55, ya), (55, pick)], "one", "zero_many")
    erd.rel(d, [(45, pick), (45, ask_top)], "one", "zero_many")
    erd.rel(d, [(39, 19.4), (19, 19.4)], "one", "zero_many")
    d.text(29, 21.4, "붙는다", size=9.5, color=P["dim"])
    erd.rel(d, [(90, 15.5), (90, adv)], "one", "zero_one")
    erd.rel(d, [(81, 13.4), (61, 13.4)], "zero_one", "zero_many")
    d.text(71, 15.4, "답한다", size=9.5, color=P["dim"])

    # 색의 뜻
    for x, s, fill in ((1, "이미 있는 엔터티", "gray"), (21, "새로 만드는 엔터티", "blue")):
        d.box(x + 0.2, 3.2, 2.4, 2.0, P[fill], lw=1.0, r=0.01)
        d.text(x + 3.8, 4.1, s, size=9, color=P["dim"], ha="left")


diagram("28-erd", draw, w=10, h=5.1, xmax=100, ymax=51)
