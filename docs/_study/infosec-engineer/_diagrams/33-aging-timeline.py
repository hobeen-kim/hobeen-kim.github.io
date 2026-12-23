"""CH33 2절 비밀번호의 나이와 shadow의 4~7번째 칸 (light/dark PNG)."""
from _common import diagram

POINTS = [
    (6, "2026-12-22", "마지막으로 바꾼 날\n(3번째 칸)"),
    (24, "12-23", "최소 1일\n(4번째 칸)"),
    (50, "2027-03-15", "7일 전부터 경고\n(6번째 칸)"),
    (68, "03-22", "최대 90일: 만료\n(5번째 칸)"),
    (92, "04-21", "만료 뒤 30일\n(7번째 칸)"),
]
SPANS = [(6, 24, "다시 못 바꾼다", "chip"), (24, 50, "마음대로 쓰고 바꾼다", "blue"),
         (50, 68, "쓰면서 알림을 받는다", "blue"), (68, 92, "들어오면 바꿔야 한다", "gray"),
         (92, 100, "못 들어온다", "chip")]


def draw(d):
    P = d.P
    for x1, x2, label, color in SPANS:
        d.box(x1 + 0.2, 10, min(x2, 99.8) - x1 - 0.4, 7, P[color])
    for x1, x2, label, _ in SPANS:
        mid = (x1 + min(x2, 100)) / 2
        text = label if x2 - x1 > 12 else label.replace(" ", "\n")
        d.text(mid, 13.5, text, size=10.5)
    for x, day, label in POINTS:
        d.ax.plot([x, x], [8.4, 19], color=P["accent"], lw=2, zorder=6)
        d.text(x, 21.4, day, size=11.5)
        d.text(x, 4.6, label, size=10.5, color=P["dim"])


diagram("33-aging-timeline", draw, w=12, h=2.7, ymax=24)
