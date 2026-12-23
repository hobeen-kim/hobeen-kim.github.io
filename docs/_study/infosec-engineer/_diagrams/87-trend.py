"""CH87 4절 넉 달 동안 찾은 취약점: 새로 나온 것과 전에도 나온 것 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 40
LEFT, UNIT, H = 12.0, 1.72, 5.0   # 막대가 시작하는 x, 한 건의 폭, 막대의 두께
ROWS = [("1월", 0, 40), ("2월", 12, 18), ("3월", 14, 11), ("4월", 16, 4)]   # (달, 전에도 나온 것, 새로 나온 것)


def draw(d):
    P = d.P
    d.box(LEFT, 36.0, 2.2, 1.9, P["brown"], ec=P["orange"], r=0.01)
    d.text(LEFT + 3.2, 36.9, "전에도 나온 것", size=SIZE - 0.5, ha="left")
    d.box(LEFT + 24, 36.0, 2.2, 1.9, P["blue"], r=0.01)
    d.text(LEFT + 27.2, 36.9, "새로 나온 것", size=SIZE - 0.5, ha="left")
    d.text(98.6, 36.9, "단위: 건", size=SIZE - 1, color=P["dim"], ha="right")

    for i, (month, old, new) in enumerate(ROWS):
        y = 27.0 - i * 8.2
        d.text(LEFT - 2.0, y + H / 2, month, size=SIZE, ha="right")
        x = LEFT
        for n, fill, edge in ((old, "brown", "orange"), (new, "blue", "edge")):
            if not n:
                continue
            d.box(x, y, n * UNIT - 0.5, H, P[fill], ec=P[edge], r=0.01)
            d.text(x + (n * UNIT - 0.5) / 2, y + H / 2, str(n), size=SIZE)
            x += n * UNIT
        d.text(x + 1.2, y + H / 2, f"모두 {old + new}", size=SIZE, color=P["dim"], ha="left")


diagram("87-trend", draw, w=9.6, h=YMAX * 0.1, ymax=YMAX)
