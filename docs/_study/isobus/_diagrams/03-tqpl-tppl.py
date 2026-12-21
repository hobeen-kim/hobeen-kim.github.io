"""CH3 8절 네 가닥 방식(TQPL)과 두 가닥 방식(TPPL)이 버스의 끝을 맺는 방법 (light/dark PNG)."""
from _common import diagram

ECUS = (33, 50, 67)


def lane(d, top, title, wires, end, end_key, stub):
    """wires: [(이름, 색 키)], 위에서 아래로 그린다."""
    P = d.P
    gap = 2.6
    h = gap * (len(wires) - 1)
    bottom = top - h
    mid = (top + bottom) / 2

    d.text(1, top + 6.6, title, size=12, weight="bold", ha="left")
    for x in (3, 81):
        d.box(x, mid - 5, 16, 10, P[end_key], ec=P["accent"] if end_key == "purple" else None)
        d.text(x + 8, mid, end, size=10.5)
    for i, (name, key) in enumerate(wires):
        y = top - i * gap
        d.arrow(19, y, 81, y, color=P[key], lw=2.2, style="-")
        d.text(20.2, y + 0.95, name, size=8.5, color=P[key], ha="left")
    for x in ECUS:
        d.arrow(x + 4, bottom - 0.3, x + 4, bottom - 5.2, color=P["dim"], lw=1.6, style="-")
        d.box(x - 1.5, bottom - 10.2, 11, 5, P["blue"])
        d.text(x + 4, bottom - 7.7, "ECU", size=10)
    d.text(ECUS[-1] + 5.2, bottom - 2.8, stub, size=9.5, color=P["dim"], ha="left")


def draw(d):
    lane(d, 53, "TQPL (네 가닥)",
         [("CAN_H", "accent"), ("CAN_L", "accent"), ("TBC_PWR", "violet"), ("TBC_RTN", "violet")],
         "TBC\n150 Ω", "purple", "스텁 1 m까지")
    lane(d, 19, "TPPL (두 가닥)",
         [("CAN_H", "accent"), ("CAN_L", "accent")],
         "저항\n120 Ω", "gray", "스텁 3 m까지")


diagram("03-tqpl-tppl", draw, w=11, h=6.6, xmax=100, ymax=62)
