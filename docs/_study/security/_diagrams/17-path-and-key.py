"""옆 서버로 넘어가려면 길과 열쇠가 모두 있어야 한다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    scenes = (
        ("길도 있고 열쇠도 있다", "넘어간다", None),
        ("열쇠는 있는데 길이 없다", "닿지 못한다", "path"),
        ("길은 있는데 열쇠가 없다", "열지 못한다", "key"),
    )
    w, bw, step = 29.0, 8.2, 34.0
    for i, (title, result, missing) in enumerate(scenes):
        x = 1.5 + i * step
        d.text(x + w / 2, 25.6, title, size=11.2, weight="bold")
        d.box(x, 9.4, bw, 10.6, P["brown"])
        d.text(x + bw / 2, 14.7, "뚫린\n서버", size=10.4)
        locked = missing == "key"
        d.box(x + w - bw, 9.4, bw, 10.6, P["green"], ec=P["accent"] if locked else None, lw=2.6 if locked else 1.4)
        d.text(x + w - bw / 2, 14.7, "옆\n서버", size=10.4)
        x1, x2 = x + bw + 0.6, x + w - bw - 0.6
        mid = (x1 + x2) / 2
        if missing == "path":
            d.arrow(x1, 12.6, mid - 0.6, 12.6, color=P["orange"])
            ax.plot([mid, mid], [9.6, 15.4], color=P["accent"], lw=3.4, solid_capstyle="round", zorder=5)
        else:
            d.arrow(x1, 12.6, x2, 12.6, color=P["orange"])
        d.text(mid, 18.0, "열쇠 없음" if locked else "열쇠\n(적힌 비밀번호)", size=9.4)
        d.text(x + w / 2, 4.8, result, size=11, color=P["accent"] if missing else P["orange"], weight="bold")
    for i in (1, 2):
        x = 1.5 + i * step - (step - w) / 2
        ax.plot([x, x], [3, 27], color=P["edge"], lw=0.9, ls=(0, (4, 4)))


diagram("17-path-and-key", draw, w=10.4, h=2.8, ymax=28)
