"""CH96 4절 접근 통제와 복제 통제가 막는 자리와 금지되는 것 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 36
Y, H = 21.0, 9.0


def draw(d):
    P, ax = d.P, d.ax
    for x, w, color, label in ((1, 15, "gray", "보려는 사람"), (42.5, 15, "green", "저작물"), (84, 15, "gray", "베낀 사본")):
        d.box(x, Y, w, H, P[color])
        d.text(x + w / 2, Y + H / 2, label, size=SIZE, weight="bold")
    for x1, x2, name, kinds, rules in (
            (16.6, 42.1, "접근 통제", "암호화, 정품 인증", (("뚫는 것", "금지"), ("뚫는 도구", "금지"))),
            (58.1, 83.6, "복제 통제", "복사 방지, 인쇄 막기", (("뚫는 것", "따로 금지하지 않음"), ("뚫는 도구", "금지")))):
        cx = (x1 + x2) / 2
        d.arrow(x1, Y + H / 2, x2, Y + H / 2, color=P["dim"])
        ax.plot([cx, cx], [Y - 1.6, Y + H + 1.6], color=P["accent"], lw=5, solid_capstyle="butt", zorder=5)
        d.text(cx, Y + H + 4.0, name, size=SIZE + 1, weight="bold", color=P["accent"])
        d.box(cx - 17, 1.0, 34, 16.4, P["chip"], ec=P["accent"], lw=1.6)
        d.text(cx, 14.4, kinds, size=SIZE - 0.5, color=P["dim"])
        for i, (what, rule) in enumerate(rules):
            y = 9.4 - i * 5.0
            d.text(cx - 14.6, y, what, size=SIZE, ha="left")
            d.text(cx + 14.6, y, rule, size=SIZE, ha="right", weight="bold",
                   color=P["orange"] if rule == "금지" else P["dim"])


diagram("96-protection-measures", draw, w=9.6, h=YMAX * 0.1, ymax=YMAX)
