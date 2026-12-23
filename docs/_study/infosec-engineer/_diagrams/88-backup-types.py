"""CH88 4절 증분과 차등이 날마다 담는 범위, 목요일에 되살릴 때 꺼내는 것 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 48
LEFT, DAY = 14.0, 17.0
DAYS = ["일", "월", "화", "수", "목"]
BH = 4.2


def draw(d):
    P = d.P

    def at(i):
        return LEFT + i * DAY

    for i, day in enumerate(DAYS):
        d.text(at(i) + DAY / 2, 45.6, f"{day}요일", size=SIZE, weight="bold")

    def panel(y, h, name, bars, need):
        d.text(1.0, y + h / 2, name, size=SIZE + 0.5, weight="bold", ha="left")
        d.box(LEFT, y, DAY * 5, h, P["chip"], r=0.01)
        for i in range(1, 5):
            d.ax.plot([at(i)] * 2, [y, y + h], color=P["edge"], lw=0.8, ls=(0, (3, 4)), zorder=1)
        d.box(at(0) + 1.6, y + 1.4, DAY - 3.2, h - 2.8, P["green"], ec=P["accent"], lw=2.4, r=0.01)
        d.text(at(0) + DAY / 2, y + h / 2, "전체", size=SIZE + 1, weight="bold")
        for r, (label, a, b) in enumerate(bars):
            by = y + h - 1.4 - (r + 1) * BH - r * 0.6
            on = label in need
            # 막대는 앞의 백업이 끝난 때부터 그날 밤까지를 덮는다
            d.box(at(a) + DAY - 1.0, by, (b - a) * DAY, BH, P["blue"], ec=P["accent"] if on else None,
                  lw=2.4 if on else 1.2, r=0.01)
            d.text(at(a) + DAY - 1.0 + (b - a) * DAY / 2, by + BH / 2, label, size=SIZE)
        d.box(at(4) + 2.6, y + h / 2 - 2.6, DAY - 3.6, 5.2, P["brown"], ec=P["orange"], r=0.01)
        d.text(at(4) + 2.6 + (DAY - 3.6) / 2, y + h / 2, "고장", size=SIZE)

    panel(26.6, 17.0, "증분", [("월 증분", 0, 1), ("화 증분", 1, 2), ("수 증분", 2, 3)], {"월 증분", "화 증분", "수 증분"})
    panel(5.6, 17.0, "차등", [("월 차등", 0, 1), ("화 차등", 0, 2), ("수 차등", 0, 3)], {"수 차등"})
    d.box(LEFT, 1.0, 2.6, 2.4, P["bg"], ec=P["accent"], lw=2.4, r=0.01)
    d.text(LEFT + 3.8, 2.2, "목요일에 되살릴 때 꺼내는 것", size=SIZE - 0.5, ha="left")


diagram("88-backup-types", draw, w=10.4, h=YMAX * 0.104, ymax=YMAX)
