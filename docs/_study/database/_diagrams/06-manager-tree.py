"""6장 3절: staff의 manager_id가 같은 테이블의 id를 가리키고, 그 값을 따라가면 조직도가 되는 모습 (light/dark PNG)."""
from _common import ROW_H, cell, diagram, table

STAFF = [("1", "유진", "NULL"), ("2", "소라", "1"), ("3", "준호", "1"), ("4", "하은", "2"),
         ("5", "도윤", "3"), ("6", "서연", "1"), ("7", "지우", "6"), ("8", "민서", "3")]
AT = {"1": (68, 28.6), "2": (46, 16.6), "3": (68, 16.6), "6": (90, 16.6),   # 번호: (가운데 x, 아래 y)
      "4": (46, 4.6), "5": (60.5, 4.6), "8": (75.5, 4.6), "7": (90, 4.6)}
NO, NAME = 4, 8


def draw(d):
    P = d.P
    table(d, 1, 33, "staff", ("id", "name", "manager_id"), STAFF, (5, 9, 12), marks={(0, 2): "bg"})
    d.text(AT["2"][0] - (NO + NAME) / 2, 34.4, "manager_id를 따라가면", size=10.5, ha="left")
    for no, name, boss in STAFF:
        x, y = AT[no]
        left = x - (NO + NAME) / 2
        cell(d, left, y, NO, no, P["blue"])
        cell(d, left + NO, y, NAME, name, P["blue"])
        if boss in AT:
            bx, by = AT[boss]
            d.arrow(x, y + ROW_H + 0.3, bx + (x - bx) * 0.14, by - 0.3, lw=1.8)


diagram("06-manager-tree", draw, w=10, h=3.65, xmax=100, ymax=36.5)
