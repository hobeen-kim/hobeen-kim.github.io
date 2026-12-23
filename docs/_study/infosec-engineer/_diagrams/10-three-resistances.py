"""CH10 2절 세 가지 안전성: 공격자가 쥔 것과 찾아내야 하는 것 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11.6, 33
TOP, BOTTOM = 21.5, 9.5
BH = 5.6
PANELS = [
    ("역상 저항성", [("글", "find")], ("해시값", "have")),
    ("제2 역상 저항성", [("글 1", "have"), ("글 2", "find")], ("같은 해시값", "")),
    ("충돌 저항성", [("글 1", "find"), ("글 2", "find")], ("같은 해시값", "")),
]


def draw(d):
    P = d.P

    def node(x, y, w, label, state, color):
        look = {"have": (P[color], P["accent"], 2.6), "find": (P["brown"], P["orange"], 2.6), "": (P[color], None, 1.4)}
        fc, ec, lw = look[state]
        d.box(x - w / 2, y - BH / 2, w, BH, fc, ec=ec, lw=lw)
        d.text(x, y, label, size=11.5)

    for i, (title, texts, (digest, state)) in enumerate(PANELS):
        cx = 17 + 33 * i
        d.box(cx - 15.6, 4.6, 31.2, YMAX - 5.4, P["chip"])
        d.text(cx, YMAX - 3.6, title, size=13)
        xs = [cx] if len(texts) == 1 else [cx - 7.2, cx + 7.2]
        for (label, how), x in zip(texts, xs):
            node(x, TOP, 11, label, how, "green")
            d.arrow(x, TOP - BH / 2 - 0.2, cx + (x - cx) * 0.35, BOTTOM + BH / 2 + 0.3, color=P["edge"])
        node(cx, BOTTOM, 15, digest, state, "blue")

    for x, color, fill, label in ((25, "accent", "green", "공격자가 쥐고 있는 것"), (58, "orange", "brown", "찾아내야 하는 것")):
        d.box(x, 1.0, 3.2, 1.9, P[fill], ec=P[color], lw=2.2)
        d.text(x + 4.6, 1.95, label, size=10.5, ha="left")


diagram("10-three-resistances", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
