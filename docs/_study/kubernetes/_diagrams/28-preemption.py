"""28장 1절: 자리가 찬 노드에서 통계 파드가 밀려나고 급한 farm-api-rush가 앉는다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram

W = 27
PANELS = [(1.5, "자리가 없다"), (36.5, "밀어낸다"), (71.5, "급한 파드가 앉았다")]


def draw(d):
    P = d.P

    def pod(x, y, text, ec=None, lw=1.4, dashed=False):
        d.ax.add_patch(FancyBboxPatch(
            (x + 1.8, y), W - 3.6, 6.4, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=lw,
            edgecolor=ec or P["edge"], facecolor=P["bg"] if dashed else P["blue"],
            linestyle=(0, (4, 3)) if dashed else "-", zorder=3))
        d.text(x + W / 2, y + 3.2, text, size=9.5)

    for i, (x, title) in enumerate(PANELS):
        d.text(x + W / 2, 45, title, size=11.5)
        d.text(x + W / 2, 41.4, "기다리는 파드", size=9, color=P["dim"])
        for j, name in enumerate(("saessak-worker", "saessak-worker2")):
            y = 14.6 - j * 13
            d.box(x, y, W, 11.4, P["chip"])
            d.text(x + W / 2, y + 9.6, f"노드 {name} (자리 1)", size=9, color=P["dim"])

    a, b, c = (p[0] for p in PANELS)
    for x in (a, b):
        pod(x, 33, "farm-api-rush\n우선순위 1000", ec=P["accent"], lw=2.4)
    pod(c, 33, "stats-worker-…-fffsh\n우선순위 0 (새 파드)", ec=P["orange"], lw=2.0)
    for x in (a, b, c):
        pod(x, 15.6, "stats-worker-…-67tb4\n우선순위 0")
    pod(a, 2.6, "stats-worker-…-jgklc\n우선순위 0")
    pod(b, 2.6, "stats-worker-…-jgklc\n꺼지는 중", ec=P["orange"], lw=2.0, dashed=True)
    pod(c, 2.6, "farm-api-rush\n우선순위 1000", ec=P["accent"], lw=2.4)
    for x in (a, b):
        d.arrow(x + W + 1.2, 23.5, x + 35 - 1.2, 23.5)


diagram("28-preemption", draw, w=11, h=5.1, ymax=47.5)
