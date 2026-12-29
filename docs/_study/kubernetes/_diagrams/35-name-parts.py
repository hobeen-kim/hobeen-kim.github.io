"""35장 2절: 이름의 다섯 토막과 줄여 부를 수 있는 범위 (light/dark PNG)."""
from _common import diagram

PARTS = [("farm-db-0", "파드", 17, "blue"), ("farm-db", "서비스", 15, "green"),
         ("farm", "네임스페이스", 15, "chip"), ("svc", "서비스라는 표시", 15, "gray"),
         ("cluster.local", "클러스터의 도메인", 20, "gray")]


def draw(d):
    P = d.P
    x, edges = 4, []
    for i, (name, mean, w, color) in enumerate(PARTS):
        d.box(x, 25, w, 8, P[color])
        d.text(x + w / 2, 29, name, size=11.5)
        d.text(x + w / 2, 36, mean, size=10, color=P["dim"])
        edges.append((x, x + w))
        x += w + 2.4
        if i < len(PARTS) - 1:
            d.text(x - 1.2, 27, ".", size=16)
    for y, end, label in [(18, 1, "같은 네임스페이스에서 부를 때"), (10.5, 2, "다른 네임스페이스에서 부를 때"),
                          (3, 4, "전체 이름")]:
        x2 = edges[end][1]
        d.ax.plot([4, x2], [y, y], color=P["accent"], lw=2.4)
        for xe in (4, x2):
            d.ax.plot([xe, xe], [y - 1, y + 1], color=P["accent"], lw=2.4)
        if end == 4:
            d.text((4 + x2) / 2, y + 2.6, label, size=10)
        else:
            d.text(x2 + 2, y, label, size=10, ha="left")


diagram("35-name-parts", draw, w=10, h=4, ymax=40)
