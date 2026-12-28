"""36장 5절: 인덱스를 앞으로, 거꾸로 읽을 때와 회원은 앞으로 시각은 거꾸로 읽어야 할 때의 길 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

X0, W, GAP, H = 1, 25, 1.0, 4.4
ROWS = [
    (27.4, "ORDER BY member_id, ordered_at", "앞에서부터 읽는다", "forward"),
    (15.4, "ORDER BY member_id DESC, ordered_at DESC", "뒤에서부터 읽는다", "backward"),
    (3.4, "ORDER BY member_id, ordered_at DESC", "한 줄로 읽을 수 없다", "mixed"),
]


def draw(d):
    P = d.P
    end = X0 + W * 3 + GAP * 2
    for y, order, note, way in ROWS:
        d.text(X0, y + H + 3.9, order, size=11, ha="left")
        d.text(end + 2.2, y + H / 2 - 0.1, note, size=10.5, ha="left")
        spans = []
        for i in range(3):
            x = X0 + i * (W + GAP)
            spans.append((x, x + W))
            d.ax.add_patch(Rectangle((x, y), W, H, facecolor=P["green"], edgecolor=P["edge"], lw=1.1, zorder=2))
            d.text(x + W / 2, y + H / 2 - 0.1, f"{i + 1}번 회원", size=10.5)
            d.text(x + 0.9, y + H / 2 - 0.1, "이른 것", size=9, color=P["dim"], ha="left")
            d.text(x + W - 0.9, y + H / 2 - 0.1, "늦은 것", size=9, color=P["dim"], ha="right")
        ay = y + H + 1.4
        if way == "forward":
            d.arrow(X0, ay, end, ay, lw=2.2)
        elif way == "backward":
            d.arrow(end, ay, X0, ay, lw=2.2)
        else:
            for a, b in spans:
                d.arrow(b - 0.3, ay, a + 0.3, ay, lw=2.2, color=P["orange"])


diagram("36-directions", draw, w=10, h=3.85, xmax=100, ymax=38.5)
