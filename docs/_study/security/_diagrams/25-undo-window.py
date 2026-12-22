"""지운 뒤 되돌릴 수 있는 기간: 밭, 밭 사진, 데이터베이스 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    x0, day = 24, 2.35
    rows = (("밭과 작업 기록", 30, "지웠다는 표시만 남긴다"),
            ("밭 사진", 30, "옛 판을 남긴다"),
            ("데이터베이스", 14, "자동 백업을 남긴다"))
    h, gap, top = 5.2, 2.2, 23.2
    for i, (name, days, how) in enumerate(rows):
        y = top - (i + 1) * h - i * gap
        d.text(11.5, y + h / 2, name, size=11.2, weight="bold")
        d.box(x0 + 0.3, y, days * day - 0.6, h, P["green"], ec=P["accent"], lw=1.6, r=0.02)
        d.text(x0 + days * day / 2, y + h / 2, how, size=10.8)
        end = x0 + days * day
        d.text(end + 0.9, y + h / 2, f"{days}일", size=10.8, ha="left", color=P["dim"])
    d.ax.plot([x0, x0], [0.8, 24.4], color=P["orange"], lw=2.0)
    d.text(x0, 26.4, "지운 날", size=11)


diagram("25-undo-window", draw, w=10, h=2.9, ymax=28.5)
