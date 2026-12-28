"""14장 3절: 상품 셋이 CASE의 조건을 위에서부터 만나다가 처음 참이 된 곳에서 멈추는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

WHEN = ["WHEN stock = 0 THEN '품절'", "WHEN stock < 50 THEN '곧 떨어짐'", "ELSE '넉넉함'"]
ITEMS = [("물뿌리개", 0, "품절"), ("요소 비료 20kg", 35, "곧 떨어짐"), ("모종삽", 80, "넉넉함")]
ANSWERS = [["0 = 0: 참", None, None],
           ["35 = 0: 거짓", "35 < 50: 참", None],
           ["80 = 0: 거짓", "80 < 50: 거짓", "남은 것은 모두"]]
X0, W, GAP = 38, 17, 3.6
H, STEP = 4.4, 7.0


def draw(d):
    P = d.P
    top = 27.2
    for r, s in enumerate(WHEN):
        y = top - 7.6 - r * STEP
        d.ax.add_patch(Rectangle((1, y), 32, H, facecolor=P["purple"], edgecolor=P["edge"], lw=1.0, zorder=2))
        d.text(2.6, y + H / 2 - 0.1, s, size=10.5, ha="left")
    for c, (name, stock, _) in enumerate(ITEMS):
        x = X0 + c * (W + GAP)
        cx = x + W / 2
        d.ax.add_patch(Rectangle((x, top - 1.4), W, H - 0.6, facecolor=P["blue"], edgecolor=P["edge"], lw=1.0, zorder=2))
        d.text(cx, top + 0.4, f"{name}: {stock}", size=10)
        prev = top - 1.4
        for r in range(3):
            y = top - 7.6 - r * STEP
            s = ANSWERS[c][r]
            if s is None:
                d.ax.add_patch(Rectangle((x, y), W, H, facecolor=P["bg"], edgecolor=P["edge"], lw=1.0, ls=(0, (3, 3)), zorder=2))
                d.text(cx, y + H / 2 - 0.1, "묻지 않는다", size=9.5, color=P["dim"])
                continue
            hit = r == 2 or ANSWERS[c][r + 1] is None
            d.arrow(cx, prev - 0.1, cx, y + H + 0.1, lw=1.7)
            d.ax.add_patch(Rectangle((x, y), W, H, facecolor=P["blue"] if hit else P["bg"], edgecolor=P["accent"] if hit else P["edge"],
                                     lw=2.6 if hit else 1.0, zorder=3))
            d.text(cx, y + H / 2 - 0.1, s, size=10, color=None if hit else P["dim"])
            prev = y
    for c, (_, _, state) in enumerate(ITEMS):
        d.text(X0 + c * (W + GAP) + W / 2, 2.2, state, size=11, color=P["accent"])
    d.text(1, 2.2, "결과", size=10.5, ha="left")


diagram("14-case-flow", draw, w=10, h=3.05, xmax=100, ymax=30.5)
