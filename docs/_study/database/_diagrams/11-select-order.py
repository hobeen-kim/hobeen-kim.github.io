"""11장 4절: SELECT 문을 적는 순서와 실행되는 순서. 다른 것은 SELECT의 자리뿐이다 (light/dark PNG)."""
from _common import badge, diagram

WRITTEN = ["SELECT", "FROM", "WHERE", "GROUP BY", "HAVING", "ORDER BY", "LIMIT"]
RUN = ["FROM", "WHERE", "GROUP BY", "HAVING", "SELECT", "ORDER BY", "LIMIT"]
LATER = {"GROUP BY", "HAVING"}  # 16장에서 배운다


def draw(d):
    P = d.P
    top, step, h, w = 29.6, 4.1, 3.2, 24
    lx, rx = 12, 64
    d.text(lx + w / 2, top + 2.2, "적는 순서", size=10.5)
    d.text(rx + w / 2, top + 2.2, "실행되는 순서", size=10.5)
    for i, (a, b) in enumerate(zip(WRITTEN, RUN)):
        y = top - step * i - h
        for x, name in ((lx, a), (rx, b)):
            hot = name == "SELECT"
            d.box(x, y, w, h, P["blue" if hot else "gray"], ec=P["accent"] if hot else None, lw=2.2 if hot else 1.2)
            d.text(x + w / 2, y + h / 2 - 0.1, f"{name} (16장)" if name in LATER else name, size=10,
                   color=P["dim"] if name in LATER else None)
        badge(d, rx - 2.6, y + h / 2, i + 1)
    for i, name in enumerate(WRITTEN):
        j, hot = RUN.index(name), name == "SELECT"
        y1, y2 = (top - step * k - h / 2 for k in (i, j))
        d.arrow(lx + w + 0.6, y1, rx - 4.4, y2, color=None if hot else P["edge"], lw=2.2 if hot else 1.1)


diagram("11-select-order", draw, w=10, h=3.4, xmax=100, ymax=34)
