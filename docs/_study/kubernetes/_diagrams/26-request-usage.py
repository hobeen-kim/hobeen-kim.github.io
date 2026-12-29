"""26장 2절: 요청의 합은 노드를 거의 채웠지만 실제로 쓰는 CPU는 조금이다 (light/dark PNG)."""
from _common import diagram

CAP = 4000
NODES = [("saessak-worker", 3070, 415), ("saessak-worker2", 3110, 502)]
X0, FULL = 20, 60


def bar(d, y, value, color, label, h=5):
    P = d.P
    d.box(X0, y, FULL, h, P["bg"])
    d.box(X0, y, FULL * value / CAP, h, P[color])
    d.text(X0 + FULL + 1.5, y + h / 2, label, size=10, ha="left")


def draw(d):
    P = d.P
    for i, (name, req, use) in enumerate(NODES):
        y = 28 - i * 16
        d.text(1, y + 2.4, name, size=10.5, ha="left")
        bar(d, y + 3, req, "blue", f"요청의 합 {req}m")
        bar(d, y - 3, use, "green", f"실제로 쓰는 양 {use}m")
        left = X0 + FULL * req / CAP
        d.text((left + X0 + FULL) / 2, y + 5.5, f"{CAP - req}m", size=9.5, color=P["orange"])
    d.text(X0, 38.4, "0", size=9.5, color=P["dim"])
    d.text(X0 + FULL, 38.4, "CPU 4개(4000m)", size=9.5, color=P["dim"])
    w = FULL * 2500 / CAP
    d.box(X0, 1.2, w, 5, P["blue"], ec=P["orange"], lw=2.4)
    d.text(X0 + w / 2, 3.7, "기다리는 파드의 요청 2500m", size=10)
    d.text(X0 + w + 1.8, 3.7, "어느 빈칸에도 들어가지 않는다", size=10, color=P["orange"], ha="left")


diagram("26-request-usage", draw, w=11, h=4.6, ymax=41)
