"""49장 3절: 컨트롤 플레인 셋을 하나씩 올린 다음 워커 노드를 하나씩 비우고 올리는 차례 (light/dark PNG)."""
from _common import diagram

# 이름, 올리기 시작하는 x, 색
ROWS = [
    ("컨트롤 플레인 1", 26, "purple", "apply"),
    ("컨트롤 플레인 2", 38.5, "purple", "node"),
    ("컨트롤 플레인 3", 51, "purple", "node"),
    ("워커 노드 1", 66, "blue", "node"),
    ("워커 노드 2", 79, "blue", "node"),
]
W = 11.5


def draw(d):
    P = d.P
    for i, (name, x, color, cmd) in enumerate(ROWS):
        y = 31.5 - i * 7.4
        d.text(9.5, y + 2.6, name, size=10.5)
        d.box(19, y, x - 19, 5.2, P["chip"])
        d.box(x, y, W, 5.2, P["bg"], ec=P["orange"], lw=2.2)
        d.text(x + W / 2, y + 2.6, f"upgrade {cmd}", size=9.5)
        d.box(x + W, y, 98 - x - W, 5.2, P[color])
        d.text((x + W + 98) / 2, y + 2.6, "1.38", size=10)
        d.text((19 + x) / 2, y + 2.6, "1.37", size=10, color=P["dim"])
    d.ax.plot([63.7, 63.7], [0.6, 38], color=P["dim"], lw=1.3, ls=(0, (4, 3)), zorder=6)
    d.text(42, 40.2, "먼저 컨트롤 플레인을 하나씩", size=10.5, color=P["dim"])
    d.text(81.5, 40.2, "그다음 워커 노드를 하나씩", size=10.5, color=P["dim"])


diagram("49-upgrade-order", draw, w=11, h=4.7, ymax=42.5)
