"""34장 3절: 이어 둔 연결 넷은 파드를 늘려도 옮겨 가지 않는다 (light/dark PNG)."""
from _common import diagram


def side(d, x0, title, third):
    P = d.P
    d.text(x0 + 22, 47.5, title, size=11)
    d.box(x0, 18, 13, 16, P["blue"])
    d.text(x0 + 6.5, 26, "부르는 앱\n(연결 넷)", size=10)
    pods = [("d85bl", 35, 1), ("fdlmz", 20.5, 3)] + ([("f6k7p", 6, 0)] if third else [])
    for name, y, n in pods:
        d.box(x0 + 31, y, 13, 9, P["blue"] if n else P["chip"], ec=None if n else P["orange"])
        d.text(x0 + 37.5, y + 4.5, f"farm-web\n…{name}", size=9.5)
        for k in range(n):
            dy = (k - (n - 1) / 2) * 2.6
            d.arrow(x0 + 13.4, (30.5 if name == "d85bl" else 25) + dy, x0 + 30.6, y + 4.5 + dy)
    if third:
        d.text(x0 + 29.5, 10.5, "새 파드로 가는 연결은 없다", size=9.5, color=P["orange"], ha="right")


def draw(d):
    side(d, 2, "파드가 둘일 때", False)
    side(d, 54, "셋으로 늘린 뒤", True)
    d.ax.plot([50, 50], [4, 47], color=d.P["edge"], lw=0.9, ls=":")


diagram("34-pool", draw, w=10.5, h=5, ymax=50)
