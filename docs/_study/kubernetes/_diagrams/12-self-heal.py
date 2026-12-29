"""12장 4절: 파드 하나를 지우면 적힌 수보다 모자라고, 같은 틀로 새 파드를 만들어 채운다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram

KEEP = [("htq7g", "saessak-worker, 10.244.2.31"), ("kfgvx", "saessak-worker2, 10.244.1.162")]
W, H = 27, 7.6


def pod(d, x, y, name, where, ec=None, lw=1.4):
    d.box(x, y, W, H, d.P["blue"], ec=ec, lw=lw)
    d.text(x + W / 2, y + H / 2, f"파드 …-{name}\n{where}", size=9.5)


def draw(d):
    P = d.P
    panels = [(1.5, "지우기 전", 3), (36.5, "지운 순간", 2), (71.5, "2초 뒤", 3)]
    for x, title, running in panels:
        d.text(x + W / 2, 38.6, title, size=11.5)
        short = running < 3
        d.text(x + W / 2, 35, f"적힌 수 3, 떠 있는 수 {running}", size=9.5, color=P["orange"] if short else P["dim"])
        for i, (name, where) in enumerate(KEEP):
            pod(d, x, 24.4 - i * 9.4, name, where)

    y = 24.4 - 2 * 9.4
    pod(d, panels[0][0], y, "w2ds2", "saessak-worker, 10.244.2.32", ec=P["orange"], lw=2.4)
    d.text(panels[0][0] + W / 2, 2.6, "kubectl delete pod", size=9.5, color=P["orange"])

    x = panels[1][0]
    d.ax.add_patch(FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.4,
                                  edgecolor=P["dim"], facecolor=P["bg"], linestyle=(0, (4, 3))))
    d.text(x + W / 2, y + H / 2, "빈자리", size=9.5, color=P["dim"])

    pod(d, panels[2][0], y, "2cr88", "saessak-worker2, 10.244.1.163", ec=P["accent"], lw=2.4)
    d.text(panels[2][0] + W / 2, 2.6, "같은 틀로 새로 만듦", size=9.5, color=P["accent"])

    for a in (0, 1):
        d.arrow(panels[a][0] + W + 1.2, 18.8, panels[a + 1][0] - 1.2, 18.8)


diagram("12-self-heal", draw, w=11, h=4.55, ymax=41.4)
