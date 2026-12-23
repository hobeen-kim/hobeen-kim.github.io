"""CH58 3절과 4절 미러링, 탭, 인라인의 자리 (light/dark PNG)."""
from _common import diagram

YMAX = 50
PANELS = [("미러링", "mirror"), ("탭", "tap"), ("인라인", "inline")]
PW, GAP = 31.6, 2.0


def draw(d):
    P, ax = d.P, d.ax

    def node(cx, cy, s, color, w=11.4, h=6.4, ec=None):
        d.box(cx - w / 2, cy - h / 2, w, h, P[color], ec=ec, lw=2.4 if ec else 1.4)
        d.text(cx, cy, s, size=11.5)

    x0 = (100 - PW * 3 - GAP * 2) / 2
    for i, (title, kind) in enumerate(PANELS):
        left = x0 + i * (PW + GAP)
        d.box(left, 0.8, PW, YMAX - 1.6, P["chip"])
        d.text(left + PW / 2, YMAX - 4.2, title, size=13.5, weight="bold")
        path = left + (8.0 if kind != "inline" else PW / 2)
        side = left + 25.6
        top, mid, low, bottom = 38.6, 28.0, 17.4, 6.8
        # 손님의 접속이 지나는 길
        stops = [top, low, bottom] if kind == "mirror" else [top, mid, low, bottom]
        for a, b in zip(stops, stops[1:]):
            gap_a = 3.4 if not (kind == "tap" and a == mid) else 1.9
            gap_b = 3.6 if not (kind == "tap" and b == mid) else 2.1
            d.arrow(path, a - gap_a, path, b + gap_b, color=P["text"], lw=2.4)
        node(path, top, "방화벽", "bg", ec=P["accent"])
        node(path, low, "스위치", "gray")
        node(path, bottom, "web", "blue")
        if kind == "mirror":
            node(side, low, "IDS", "bg", w=8.6)
            d.arrow(path + 6.0, low, side - 4.6, low, ls="--")
            d.text((path + side) / 2 + 0.7, low + 2.2, "복사본", size=10.5, color=P["accent"])
        elif kind == "tap":
            node(path, mid, "탭", "bg", w=7, h=3.6)
            node(side, mid, "IDS", "bg", w=8.6)
            d.arrow(path + 3.9, mid, side - 4.6, mid, ls="--")
            d.text((path + side) / 2 - 0.4, mid + 2.2, "복사본", size=10.5, color=P["accent"])
        else:
            node(path, mid, "IPS", "bg", ec=P["accent"])


diagram("58-sensor-placement", draw, w=11, h=5.4, ymax=YMAX)
