"""19장 5절: 직원을 모두 남긴 여덟 행 아래에, 부서를 모두 남긴 결과에서 짝 없는 한 행만 붙이는 모습 (light/dark PNG)."""
from _common import ROW_H, diagram, table

LEFT = [("유진", "NULL"), ("소라", "운영"), ("준호", "재배"), ("하은", "운영"),
        ("도윤", "재배"), ("서연", "배송"), ("지우", "배송"), ("민서", "재배")]
RIGHT = [("소라", "운영"), ("하은", "운영"), ("준호", "재배"), ("도윤", "재배"),
         ("민서", "재배"), ("서연", "배송"), ("지우", "배송"), ("NULL", "기획")]


def draw(d):
    P = d.P
    top, w = 36.0, (9, 9)
    table(d, 1, top, "직원을 모두 남긴 8행", ("staff", "dept"), LEFT, w, marks={(0, 1): "bg"})
    ys = table(d, 41, top, "붙인 결과 9행", ("staff", "dept"), LEFT + RIGHT[-1:], w,
               marks={(0, 1): "bg", (8, 0): "bg"})
    zs = table(d, 81, top, "부서를 모두 남긴 8행", ("staff", "dept"), RIGHT, w,
               dim=range(7), marks={(7, 0): "bg"})
    mid = (ys[0] + ys[7]) / 2
    d.arrow(20.4, mid, 40.4, mid, lw=1.9)
    d.text(30.2, mid + 1.7, "8행 모두", size=10, color=P["dim"])
    d.arrow(80.4, zs[7], 59.6, ys[8], lw=1.9)
    d.text(70, zs[7] + 1.6, "1행만", size=10, color=P["dim"])


diagram("19-full-join", draw, w=10, h=3.95, xmax=100, ymax=39.5)
