"""51장 2절: 차례로 한 두 스케줄에서는 한 명이 남고, 섞인 스케줄에서는 0명이 되는 모습 (light/dark PNG)."""
from _common import diagram

W, GAP = 27.0, 8.4          # 칸 묶음의 폭과 사이. 축 한 단위는 0.1인치다
ROW, H = 4.4, 3.4           # 한 단계의 높이와 상자의 높이
LANE = 12.8                 # 상자의 폭


def panel(d, x0, title, steps, result, hot):
    P = d.P
    d.text(x0 + W / 2, 38.6, title, size=11.5)
    d.text(x0 + LANE / 2, 35.6, "A (준호)", size=9.5, color=P["dim"])
    d.text(x0 + W - LANE / 2, 35.6, "B (도윤)", size=9.5, color=P["dim"])
    y = 34.0
    for who, label, fc in steps:
        y -= ROW
        x = x0 if who == "a" else x0 + W - LANE
        d.box(x, y, LANE, H, P[fc])
        d.text(x + LANE / 2, y + H / 2, label, size=10)
    d.box(x0 + 3, 2.0, W - 6, 4.0, P["bg"], ec=P["orange"] if hot else P["accent"], lw=2.2)
    d.text(x0 + W / 2, 4.0, result, size=11)


def draw(d):
    serial_a = [("a", "2명을 본다", "blue"), ("a", "준호를 뺀다", "brown"), ("a", "커밋", "gray"),
                ("b", "1명을 본다", "blue"), ("b", "못 빠진다", "gray")]
    serial_b = [("b" if w == "a" else "a", s.replace("준호를", "도윤을"), c) for w, s, c in serial_a]
    mixed = [("a", "2명을 본다", "blue"), ("b", "2명을 본다", "blue"), ("a", "준호를 뺀다", "brown"),
             ("b", "도윤을 뺀다", "brown"), ("a", "커밋", "gray"), ("b", "커밋", "gray")]
    for i in (1, 2):
        x = 1 + i * (W + GAP) - GAP / 2
        d.ax.plot([x, x], [2.0, 39.4], color=d.P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)
    panel(d, 1, "A가 끝난 뒤에 B", serial_a, "남은 당직 1명", False)
    panel(d, 1 + W + GAP, "B가 끝난 뒤에 A", serial_b, "남은 당직 1명", False)
    panel(d, 1 + 2 * (W + GAP), "섞여 돌 때", mixed, "남은 당직 0명", True)


diagram("51-three-schedules", draw, w=10, h=4.05, xmax=100, ymax=40.5)
