"""24장: hash % 4 → hash % 5로 샤드 수를 바꾸면 키 20개 중 16개가 이동한다."""
from matplotlib.patches import Patch

from _common import diagram


def draw(d):
    P = d.P
    n = 20
    x0, cw = 17, 4.1
    rows = [("해시 값", 19.5, None), ("샤드 4개: 해시 % 4", 12.5, 4), ("샤드 5개: 해시 % 5", 5.5, 5)]
    for label, y, _ in rows:
        d.text(x0 - 1.2, y + 2.6, label, size=9.5, ha="right")
    for h in range(n):
        x = x0 + h * cw
        d.box(x + 0.2, 19.5, cw - 0.4, 5.2, P["gray"], lw=1.0)
        d.text(x + cw / 2, 22.1, str(h), size=9.5)
        d.box(x + 0.2, 12.5, cw - 0.4, 5.2, P["chip"], lw=1.0)
        d.text(x + cw / 2, 15.1, str(h % 4), size=10)
        same = (h % 4) == (h % 5)
        d.box(x + 0.2, 5.5, cw - 0.4, 5.2, P["green"] if same else P["brown"],
              ec=P["accent"] if same else None, lw=1.8 if same else 1.0)
        d.text(x + cw / 2, 8.1, str(h % 5), size=10)
    d.legend([Patch(facecolor=P["green"], edgecolor=P["accent"], label="같은 샤드에 남음 (4개)"),
              Patch(facecolor=P["brown"], edgecolor=P["edge"], label="다른 샤드로 이동 (16개)")],
             loc="lower right", anchor=(0.995, 0.0), fontsize=9.5)


diagram("24-mod-rehash", draw, w=13, h=3.6, ymax=27.69)
