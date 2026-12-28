"""47장 4절: B가 값을 고치고 커밋하는 동안, 단계마다 A에게 새 값이 보이기 시작하는 때 (light/dark PNG).
단계마다 네 때에 실제로 읽은 값이다(MySQL 8.4): 1200 1300 1300 1300 / 1200 1200 1300 1300 / 1200 1200 1200 1300."""
from matplotlib.patches import Rectangle

from _common import diagram

X0, X1 = 24.0, 98.0                       # 띠의 왼쪽과 오른쪽 끝
T = {"read": 24.0, "update": 42.0, "commit": 60.0, "end": 79.0}
ROWS = [("READ UNCOMMITTED", "update"), ("READ COMMITTED", "commit"), ("REPEATABLE READ", "end")]
H = 4.2


def draw(d):
    P = d.P
    top = 27.4
    for key, who, what in (("read", "A", "START TRANSACTION\n첫 SELECT"), ("update", "B", "UPDATE\n(커밋 전)"),
                           ("commit", "B", "COMMIT"), ("end", "A", "COMMIT")):
        x = T[key]
        d.ax.plot([x, x], [1.0, top - 4.6], color=P["edge"], lw=1.1, ls=(0, (4, 3)), zorder=1)
        ha = "left" if key == "read" else "center"
        d.text(x, top + 1.5, f"세션 {who}", size=10, color=P["dim"], ha=ha)
        d.text(x, top - 0.9 if "\n" not in what else top - 1.0, what.split("\n")[0], size=10, ha=ha)
        if "\n" in what:
            d.text(x, top - 2.9, what.split("\n")[1], size=9.5, color=P["dim"], ha=ha)
    y = 16.0
    for name, key in ROWS:
        cut = T[key]
        for x0, x1, fc, label, hot in ((X0, cut, "blue", "1,200원", False), (cut, X1, "green", "1,300원", True)):
            d.ax.add_patch(Rectangle((x0, y), x1 - x0, H, facecolor=P[fc], edgecolor=P["accent"] if hot else P["edge"],
                                     lw=2.2 if hot else 1.0, zorder=4 if hot else 3))
            d.text((x0 + x1) / 2, y + H / 2, label, size=11)
        d.text(X0 - 1.6, y + H / 2, name, size=10.5, ha="right")
        y -= 6.6


diagram("47-when-visible", draw, w=10, h=3.05, xmax=100, ymax=30.5)
