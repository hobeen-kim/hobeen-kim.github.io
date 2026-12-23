"""CH23 2절 같은 일 셋을 세 가지 스케줄링으로 돌린 간트 차트 (light/dark PNG)."""
from _common import diagram

COLOR = {"backup": "blue", "resize": "green", "mailer": "purple"}
ROWS = [
    ("온 차례대로\n(FCFS)", [("backup", 0, 7), ("resize", 7, 11), ("mailer", 11, 12)]),
    ("짧은 것부터\n(SJF)", [("mailer", 0, 1), ("resize", 1, 5), ("backup", 5, 12)]),
    ("1초씩 돌아가며\n(라운드 로빈)", [
        ("backup", 0, 1), ("resize", 1, 2), ("mailer", 2, 3), ("backup", 3, 4), ("resize", 4, 5),
        ("backup", 5, 6), ("resize", 6, 7), ("backup", 7, 8), ("resize", 8, 9), ("backup", 9, 12)]),
]
LEFT, UNIT = 17, 6.8


def draw(d):
    P = d.P
    for i, (name, bars) in enumerate(ROWS):
        y = 31 - i * 12.5
        d.text(LEFT - 2, y + 3.5, name, size=11.5, ha="right")
        for who, a, b in bars:
            d.box(LEFT + a * UNIT + 0.15, y, (b - a) * UNIT - 0.3, 7, P[COLOR[who]], r=0.01)
            d.text(LEFT + (a + b) / 2 * UNIT, y + 3.5, who, size=10.5 if b - a > 1 else 9)
        for t in range(0, 13):
            d.ax.plot([LEFT + t * UNIT] * 2, [y - 0.9, y - 0.1], color=P["edge"], lw=1)
            d.text(LEFT + t * UNIT, y - 2.3, str(t), size=9.5, color=P["dim"])


diagram("23-gantt", draw, w=11, h=4.6, ymax=41)
