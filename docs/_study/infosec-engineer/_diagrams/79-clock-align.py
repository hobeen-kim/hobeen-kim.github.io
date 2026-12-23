"""CH79 3절 시각을 맞추기 전과 후. 값은 본문 3절의 기록과 같다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 62
X0, PER_MIN = 17.0, 6.4          # 02:16이 놓이는 자리와 1분의 폭
LANES = {"web": 20.4, "db": 13.8, "방화벽": 7.2}


def at(clock):
    h, m, s = (int(v) for v in clock.split(":"))
    return X0 + ((h - 2) * 60 + m - 16 + s / 60) * PER_MIN


def band(d, base, title, fixed):
    P, ax = d.P, d.ax
    d.box(0.8, base, 98.4, 28.4, P["chip"])
    d.text(2.4, base + 25.6, title, size=SIZE + 1, weight="bold", ha="left", color=P["accent"] if fixed else P["text"])
    for m in range(16, 29, 2):
        x = at(f"02:{m}:00")
        d.text(x, base + 2.2, f"02:{m}", size=SIZE - 1.5, color=P["dim"])
        ax.plot([x, x], [base + 4.0, base + 23.4], color=P["edge"], lw=0.8, ls=(0, (2, 5)), zorder=1)
    for name, y in LANES.items():
        d.text(2.4, base + y, name, size=SIZE, weight="bold", ha="left")

    def dot(clock, lane, label, color="text", ha="left", dx=1.4):
        x, y = at(clock), base + LANES[lane]
        ax.plot([x], [y], marker="o", ms=8, color=P[color], zorder=6)
        d.text(x + dx, y, label, size=SIZE - 0.5, ha=ha)

    dot("02:16:31", "web", "leaf.php 올림")
    dot("02:23:58", "web", "첫 요청", ha="right", dx=-1.4)
    dot("02:26:31", "web", "둘째 요청")
    start, end = ("02:26:40", "02:28:03") if fixed else ("02:22:28", "02:23:51")
    x1, x2, y = at(start), at(end), base + LANES["방화벽"]
    d.box(x1, y - 1.8, x2 - x1, 3.6, P["brown"], ec=P["orange"], r=0.01)
    d.text((x1 + x2) / 2, y, "6MB 나감", size=SIZE - 0.5)
    if fixed:
        dot("02:24:13", "db", "주문을 읽음", color="orange")
        d.arrow(at("02:23:58"), base + LANES["web"] - 1.2, at("02:24:13"), base + LANES["db"] + 1.2)
        d.arrow(at("02:26:31"), base + LANES["web"] - 1.2, x1 + 0.7, y + 2.0)
    else:
        d.box(18.4, base + LANES["db"] - 1.9, 23, 3.8, P["bg"], ec=P["orange"], r=0.01)
        d.text(29.9, base + LANES["db"], "하루 전 17:24로 적혀 있다", size=SIZE - 0.5)
        d.arrow(17.8, base + LANES["db"], 12.6, base + LANES["db"], color=P["orange"])


def draw(d):
    band(d, 32.4, "적힌 시각대로", False)
    band(d, 1.2, "시각을 맞춘 뒤", True)


diagram("79-clock-align", draw, w=11, h=YMAX * 0.1, ymax=YMAX)
