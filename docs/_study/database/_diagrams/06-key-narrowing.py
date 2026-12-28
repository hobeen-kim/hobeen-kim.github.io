"""6장 2절: 회원 테이블의 컬럼 묶음 31가지가 슈퍼 키, 후보 키, 기본 키로 좁혀지는 모습 (light/dark PNG).

이메일을 모든 회원에게서 받았다고 친 경우다. id나 email이 든 묶음이 24가지다.
"""
from _common import diagram


def sets(d, x, top, items, step=4.4, color=None):
    for i, s in enumerate(items):
        d.text(x, top - i * step, s, size=10.5, color=color, ha="left")


def draw(d):
    P = d.P
    d.box(1, 1, 98, 39, P["bg"], lw=1.4)
    d.text(3.4, 36.8, "컬럼 묶음 전체: 31가지", size=10.5, ha="left")
    sets(d, 74.5, 30.6, ["{name}", "{region}", "{joined_on}", "{name, region}", "…"], color=P["dim"])

    d.box(3.4, 3.4, 67.6, 30.4, P["gray"], lw=1.4)
    d.text(5.8, 30.6, "슈퍼 키: 24가지 (유일성)", size=10.5, ha="left")
    sets(d, 48.5, 24.4, ["{id, name}", "{id, email}", "{email, region}", "…"], color=P["dim"])

    d.box(5.8, 5.8, 39.4, 21.8, P["bg"], lw=1.4)
    d.text(8.2, 24.4, "후보 키: 2가지 (유일성, 최소성)", size=10.5, ha="left")
    for x, name, role, ec, lw in ((8.2, "{id}", "기본 키", P["accent"], 2.8), (26.5, "{email}", "대체 키", P["edge"], 1.4)):
        d.box(x, 8.2, 16.3, 12.8, P["blue"], ec=ec, lw=lw)
        d.text(x + 8.15, 16.8, name, size=11)
        d.text(x + 8.15, 12.3, role, size=10.5, color=P["accent"] if role == "기본 키" else None)


diagram("06-key-narrowing", draw, w=10, h=4.1, xmax=100, ymax=41)
