"""9장 2절: 같은 값을 DATETIME과 TIMESTAMP에 넣고 두 시간대에서 읽은 결과 (light/dark PNG)."""
from _common import diagram

ASIS, UTC = "12-22 01:00", "12-21 16:00"


def draw(d):
    P = d.P
    cols = [(15, 21), (45, 21), (77, 22)]            # 넣는 값, 저장된 값, 읽은 값의 x와 폭
    for (x, w), s in zip(cols, ("서울 세션에서 넣는 값", "저장된 값", "읽은 값")):
        d.text(x + w / 2, 38.6, s, size=10.5, color=P["dim"])

    rows = [("DATETIME", 27.6, ASIS, (ASIS, ASIS), "그대로", ("그대로", "그대로")),
            ("TIMESTAMP", 9.2, UTC, (ASIS, UTC), "9시간 빼서\nUTC로", ("9시간 더해", "그대로"))]
    for name, yc, saved, reads, into, outs in rows:
        d.text(0.5, yc, name, size=11.5, weight="bold", ha="left")
        (x1, w1), (x2, w2), (x3, w3) = cols
        d.box(x1, yc - 2.7, w1, 5.4, P["gray"])
        d.text(x1 + w1 / 2, yc, ASIS, size=11.5)
        hot = saved == UTC
        d.box(x2, yc - 2.7, w2, 5.4, P["blue"], ec=P["accent"] if hot else None, lw=2.4 if hot else 1.4)
        d.text(x2 + w2 / 2, yc, saved + (" (UTC)" if hot else ""), size=11.5, weight="bold" if hot else "normal")
        d.arrow(x1 + w1 + 0.4, yc, x2 - 0.4, yc)
        d.text((x1 + w1 + x2) / 2, yc + (3.0 if "\n" in into else 1.9), into, size=9, color=P["dim"])
        for dy, zone, value, how in ((4.4, "서울 세션", reads[0], outs[0]), (-4.4, "UTC 세션", reads[1], outs[1])):
            y = yc + dy
            d.box(x3, y - 2.7, w3, 5.4, P["gray"])
            d.text(x3 + 1.4, y, zone, size=9, color=P["dim"], ha="left")
            d.text(x3 + w3 - 1.4, y, value, size=11.5, ha="right", weight="bold" if hot and value == UTC else "normal")
            d.arrow(x2 + w2 + 0.4, yc, x3 - 0.4, y)
            d.text(x2 + w2 + 4.6, yc + (4.9 if dy > 0 else -4.9), how, size=9, color=P["dim"])
    d.ax.plot([0.5, 99], [18.4, 18.4], color=P["edge"], lw=0.9, ls=(0, (4, 4)))


diagram("09-datetime-timestamp", draw, w=10, h=4.1, xmax=100, ymax=41)
