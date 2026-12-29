"""25장 2절: CPU 하나를 셋이 쓸 때. 남으면 아무나 쓰고, 모자라면 cpu.weight(11, 11, 1)의 비율로 나눈다 (light/dark PNG)."""
from _common import diagram

X0, X1 = 20, 98
TOTAL = 23
ROWS = [
    ("남을 때", 19, [("farm-api\n필요한 만큼", 0.70, "blue"), ("남는 CPU", 0.30, None)]),
    ("모자랄 때", 5, [("farm-api\n요청 50m", 11 / TOTAL, "blue"), ("field-stats\n요청 50m", 11 / TOTAL, "brown"),
                  ("", 1 / TOTAL, "gray")]),
]


def draw(d):
    P = d.P
    for name, y, parts in ROWS:
        d.text(1.5, y + 4.2, name, size=11.5, ha="left")
        x = X0
        for label, share, color in parts:
            w = (X1 - X0) * share
            d.box(x + 0.2, y, w - 0.4, 8.4, P[color] if color else P["bg"])
            if label:
                d.text(x + w / 2, y + 4.2, label, size=10.5, color=None if color else P["dim"])
            x += w
    d.text(X1 - 0.2, 2, "요청을 안 적은 파드", size=9.5, color=P["dim"], ha="right")


diagram("25-cpu-share", draw, w=10, h=2.9, ymax=29)
