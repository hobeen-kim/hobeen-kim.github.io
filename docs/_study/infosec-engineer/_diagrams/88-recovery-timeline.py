"""CH88 2절 사고를 가운데 둔 시간선: RPO는 뒤로, RTO와 WRT와 MTD는 앞으로 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 37
HOUR = 4.4
START = 6.0
# 새벽 3시부터 지난 시간. 앞뒤 구간을 같은 눈금으로 그린다
AT = {k: START + HOUR * h for k, h in {"backup": 0, "crash": 12, "up": 17, "normal": 19, "limit": 20}.items()}
EVENTS = [("backup", "새벽 3시", "마지막 백업"), ("crash", "오후 3시", "사고"), ("up", "밤 8시", "시스템 복구"),
          ("normal", "밤 10시", "업무 정상")]


def draw(d):
    P = d.P
    base = 21.0
    d.arrow(2, base, 98, base, color=P["dim"], lw=1.8)
    for key, clock, name in EVENTS:
        x, crash = AT[key], key == "crash"
        color = P["orange"] if crash else P["text"]
        d.ax.plot([x, x], [base - 1.4, base + 1.4], color=color, lw=2.4, zorder=6)
        d.text(x, base + 6.0, clock, size=SIZE, color=P["accent"], weight="bold")
        d.text(x, base + 3.2, name, size=SIZE, color=color, weight="bold" if crash else "normal")
    d.text(AT["crash"] + 15, 34.6, "앞으로 재는 시간", size=SIZE, color=P["dim"])
    d.text((AT["backup"] + AT["crash"]) / 2, 34.6, "뒤로 재는 자료", size=SIZE, color=P["dim"])
    d.ax.plot([AT["crash"]] * 2, [9.8, 19.4], color=P["orange"], lw=1.4, ls=(0, (4, 4)), zorder=1)
    d.ax.plot([AT["crash"]] * 2, [30.4, 36.0], color=P["orange"], lw=1.4, ls=(0, (4, 4)), zorder=1)

    def bar(x1, x2, y, color, label, ec=None):
        d.box(x1, y, x2 - x1, 5.2, P[color], ec=ec, r=0.01)
        d.text((x1 + x2) / 2, y + 2.6, label, size=SIZE)

    bar(AT["backup"], AT["crash"], 12.6, "brown", "RPO가 한계를 정하는 구간\n12시간 치를 잃는다", ec=P["orange"])
    bar(AT["crash"], AT["up"], 12.6, "blue", "RTO  5시간")
    bar(AT["up"], AT["normal"], 12.6, "gray", "WRT  2시간")
    bar(AT["crash"], AT["limit"], 4.6, "bg", "MTD  8시간, 이 안에 모두 끝낸다", ec=P["accent"])


diagram("88-recovery-timeline", draw, w=10.4, h=YMAX * 0.108, ymax=YMAX)
