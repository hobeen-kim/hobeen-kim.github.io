"""CH58 2절 하루 요청 10,000건이 경보와 조용함으로 갈리는 모습. 값은 본문과 같다 (light/dark PNG)."""
from _common import diagram

TOTAL, ATTACK, HIT, ALERTS = 10000, 50, 40, 200
MISS = ATTACK - HIT
FALSE = ALERTS - HIT
NORMAL = TOTAL - ATTACK
QUIET = NORMAL - FALSE


def draw(d):
    P = d.P

    def node(x, y, w, h, name, n, color, ec=None):
        d.box(x, y, w, h, P[color], ec=ec, lw=2.4 if ec else 1.4)
        d.text(x + w / 2, y + h / 2, f"{name}\n{n:,}건", size=12)

    node(2, 16.4, 15, 8, "요청", TOTAL, "gray")
    node(29, 28.4, 15, 8, "공격", ATTACK, "brown")
    node(29, 4.4, 15, 8, "정상", NORMAL, "blue")
    d.arrow(17.4, 21.8, 28.6, 31.6, color=P["orange"])
    d.arrow(17.4, 19.0, 28.6, 9.2, color=P["edge"], lw=4.0)

    # 오른쪽은 장비의 판정으로 묶는다
    d.box(60, 22.0, 38, 17.6, P["bg"], ec=P["accent"], lw=2.4)
    d.text(79, 36.9, f"울렸다: 경보 {ALERTS:,}건", size=12.5, color=P["accent"], weight="bold")
    d.box(60, 1.2, 38, 17.6, P["bg"])
    d.text(79, 16.1, f"조용했다: {MISS + QUIET:,}건", size=12.5, color=P["dim"], weight="bold")
    node(62.5, 24.2, 15, 9, "정탐", HIT, "brown")
    node(80.5, 24.2, 15, 9, "오탐", FALSE, "blue", ec=P["orange"])
    node(62.5, 3.4, 15, 9, "미탐", MISS, "brown", ec=P["orange"])
    node(80.5, 3.4, 15, 9, "정상 판정", QUIET, "blue")

    d.arrow(44.4, 33.0, 59.6, 30.6, color=P["orange"])
    d.arrow(44.4, 30.6, 59.6, 12.6, color=P["orange"])
    d.arrow(44.4, 10.2, 59.6, 27.2, color=P["edge"], lw=2.6)
    d.arrow(44.4, 7.4, 59.6, 7.4, color=P["edge"], lw=4.0)


diagram("58-alert-tree", draw, w=11, h=4.5, ymax=41)
