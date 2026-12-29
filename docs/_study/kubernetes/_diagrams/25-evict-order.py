"""25장 4절: 메모리가 모자랄 때는 요청을 많이 넘긴 파드부터 나간다. 우선순위가 같을 때의 예시 값이다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

X0 = 27
SCALE = 0.165             # 1Mi의 폭
PODS = [
    ("먼저", "요청 64Mi", 64, 200, "136Mi 넘겼다"),
    ("다음", "요청 없음", 0, 40, "40Mi 넘겼다"),
    ("맨 뒤", "요청 300Mi", 300, 290, "넘기지 않았다"),
]


def draw(d):
    P = d.P
    for i, (order, req_label, req, use, note) in enumerate(PODS):
        y = 25 - i * 10.5
        d.text(1.5, y + 3, order, size=12, ha="left", weight="bold")
        d.text(11.5, y + 3, req_label, size=10.5, ha="left")
        inside = min(req, use)
        if inside:
            d.ax.add_patch(Rectangle(
                (X0, y), inside * SCALE, 6, facecolor=P["blue"], edgecolor=P["edge"], lw=1.2, zorder=3))
        if use > req:
            d.ax.add_patch(Rectangle(
                (X0 + req * SCALE, y), (use - req) * SCALE, 6, facecolor=P["brown"], edgecolor=P["orange"], lw=1.8, zorder=4))
        x = X0 + req * SCALE
        d.ax.plot([x, x], [y - 1.2, y + 7.2], color=P["accent"], lw=2.6, zorder=6)
        d.text(max(X0 + use * SCALE, x) + 1.8, y + 3, f"{use}Mi 쓰는 중, {note}", size=10.5, ha="left",
               color=P["orange"] if use > req else None)
    d.ax.plot([1.8, 1.8], [0.4, 3.0], color=P["accent"], lw=2.6)
    d.text(3.2, 1.7, "요청", size=9.5, color=P["dim"], ha="left")


diagram("25-evict-order", draw, w=10, h=3.5, ymax=34)
