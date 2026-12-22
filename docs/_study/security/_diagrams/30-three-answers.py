"""권한을 물으면 답이 셋이다. '모른다'가 고치기 전에는 열린 문으로, 고친 뒤에는 닫힌 문으로 간다 (light/dark PNG)."""
from _common import diagram

FONT = 11
W, H, YMAX = 11, 3.9, 39

ANSWERS = [("된다", 25.0), ("안 된다", 14.6), ("모른다\n(규칙이 없다, 답이 없다)", 3.2)]
RESULTS = {"open": ("연다", 25.0), "closed": ("막는다", 8.9)}
AH = 7.4


def panel(d, x0, title, unknown_to, unknown_color):
    P = d.P
    d.text(x0 + 22.5, YMAX - 2.4, title, size=FONT + 0.6, weight="bold")
    for label, y in ANSWERS:
        d.box(x0, y, 23, AH, P["purple"])
        d.text(x0 + 11.5, y + AH / 2, label, size=FONT - 0.2)
    for key, (label, y) in RESULTS.items():
        closed = key == "closed"
        d.box(x0 + 33, y, 12, AH, P["bg"] if closed else P["blue"],
              ec=P["accent"] if closed else None, lw=1.7 if closed else 1.4)
        d.text(x0 + 39, y + AH / 2, label, size=FONT)

    start, end = x0 + 23.4, x0 + 32.6
    mid = {k: y + AH / 2 for k, (_, y) in RESULTS.items()}
    ay = [y + AH / 2 for _, y in ANSWERS]
    d.arrow(start, ay[0], end, mid["open"], color=P["dim"], lw=1.6)
    d.arrow(start, ay[1], end, mid["closed"] + 1.4, color=P["dim"], lw=1.6)
    target = mid["open"] - 2.0 if unknown_to == "open" else mid["closed"] - 1.4
    d.arrow(start, ay[2], end, target, color=P[unknown_color], lw=2.4)


def draw(d):
    panel(d, 1.5, "고치기 전", "open", "orange")
    panel(d, 53.5, "고친 뒤", "closed", "accent")
    d.ax.plot([50, 50], [2.5, YMAX - 1.5], color=d.P["edge"], lw=1.0, ls=(0, (4, 4)))


diagram("30-three-answers", draw, w=W, h=H, ymax=YMAX)
