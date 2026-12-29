"""CH53 4절 리비전은 앞으로만 간다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    items = [
        ("1", "install", "farm-api:1.0", "blue"),
        ("2", "upgrade", "farm-api:2.0", "blue"),
        ("3", "upgrade", "farm-api:9.9", "gray"),
        ("4", "rollback", "farm-api:2.0", "blue"),
    ]
    w, gap = 18, 7
    x0 = 3.5
    xs = []
    for i, (no, how, img, c) in enumerate(items):
        x = x0 + i * (w + gap)
        xs.append(x + w / 2)
        bad = no == "3"
        d.box(x, 5, w, 13, P[c], ec=P["orange"] if bad else (P["accent"] if no == "4" else None),
              lw=2 if no in "34" else 1.4)
        d.text(x + w / 2, 14.8, f"리비전 {no}", size=11.5, weight="bold")
        d.text(x + w / 2, 11.2, img, size=10.5)
        d.text(x + w / 2, 7.6, "뜨지 못함" if bad else ("지금" if no == "4" else "앞서 돌던 것"), size=9.5,
               color=P["orange"] if bad else P["dim"])
        if i:
            d.arrow(x - gap + 0.5, 11.5, x - 0.5, 11.5)
            d.text(x - gap / 2, 14, how, size=9, color=P["dim"])
    d.path([(xs[1], 18.6), (xs[1], 23.5), (xs[3], 23.5), (xs[3], 18.9)], ls="--")
    d.text((xs[1] + xs[3]) / 2, 25.6, "2번의 매니페스트를 다시 쓴다", size=10.5, color=P["dim"])


diagram("53-revisions", draw, w=11, h=3.4, ymax=28.5)
