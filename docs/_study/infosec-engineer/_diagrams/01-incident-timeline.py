"""CH01 2절 주말의 사건 시간표: 세 성질이 깨져 있던 동안 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 36
# 시각마다의 자리. 간격은 실제 시간에 비례하지 않는다
AT = {"19:32": 25, "19:47": 39, "20:00": 53, "08:00": 73, "09:10": 86}
BARS = [
    ("기밀성", "회원 명단", 19.2, AT["19:32"], None, "한번 새면 되돌릴 수 없다"),
    ("무결성", "20418번 주문", 11.6, AT["19:47"], AT["09:10"], "틀린 수량으로 남아 있었다"),
    ("가용성", "주문 사이트", 4.0, AT["20:00"], AT["08:00"], "36시간"),
]


def draw(d):
    P = d.P
    d.text((AT["19:32"] + AT["20:00"]) / 2, 34.2, "토요일 저녁", size=SIZE, weight="bold")
    d.text((AT["08:00"] + AT["09:10"]) / 2, 34.2, "월요일 아침", size=SIZE, weight="bold")
    for clock, what in (("19:32", "명단을\n내려받음"), ("19:47", "수량을\n고침"), ("20:00", "점검 중으로\n돌림"),
                        ("08:00", "사이트를\n엶"), ("09:10", "수량을\n되돌림")):
        x = AT[clock]
        d.text(x, 31.4, clock, size=SIZE, color=P["accent"], weight="bold")
        d.text(x, 28.2, what, size=SIZE - 1)
        d.ax.plot([x, x], [2.6, 25.8], color=P["edge"], lw=1, ls=(0, (4, 4)), zorder=1)

    for name, what, y, x1, x2, label in BARS:
        d.text(1, y + 3.4, name, size=SIZE + 1, weight="bold", ha="left")
        d.text(1, y + 1.0, what, size=SIZE - 1, color=P["dim"], ha="left")
        end = x2 if x2 else 94
        d.box(x1, y, end - x1, 4.4, P["brown"], ec=P["orange"], r=0.02)
        d.text((x1 + min(end, 86)) / 2, y + 2.2, label, size=SIZE)
        if x2 is None:
            d.arrow(93.6, y + 2.2, 99.6, y + 2.2, color=P["orange"], lw=2.2)


diagram("01-incident-timeline", draw, w=9.6, h=YMAX * 0.108, ymax=YMAX)
