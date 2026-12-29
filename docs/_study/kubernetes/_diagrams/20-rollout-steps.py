"""20장 2절: 1.0 레플리카셋이 줄고 2.0 레플리카셋이 느는 동안 준비된 파드는 늘 셋이다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram

# 본문의 이벤트와 같은 순서: 때, 1.0의 수, 2.0의 준비된 수, 2.0의 준비 안 된 수
SCENES = [("바꾸기 전", 3, 0, 0), ("0초", 3, 0, 1), ("5초", 2, 1, 1), ("6초", 1, 2, 1), ("10초", 0, 3, 0)]
X0, DX, W, H, GAP = 24, 15.4, 12, 3.4, 0.9
TOP = {"old": 36, "new": 20.5}      # 묶음마다 첫 파드의 아래쪽 y


def pod(d, x, y, label, ready):
    P = d.P
    if ready:
        d.box(x, y, W, H, P["blue"])
    else:
        d.ax.add_patch(FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.4,
                                      edgecolor=P["orange"], facecolor=P["bg"], linestyle=(0, (4, 3))))
    d.text(x + W / 2, y + H / 2, label, size=9.5)


def draw(d):
    P = d.P
    for key, name, y in (("old", "1.0의 레플리카셋\n…786594486", TOP["old"]), ("new", "2.0의 레플리카셋\n…5c545fd8d5", TOP["new"])):
        d.box(1.5, y - 9.6, 97, 14.2, P["chip"])
        d.text(12, y - 2.5, name, size=10)
    d.text(12, 5.6, "준비된 파드", size=10)
    for i, (when, old, new, wait) in enumerate(SCENES):
        x = X0 + i * DX
        d.text(x + W / 2, 43.4, when, size=10.5)
        for n in range(old):
            pod(d, x, TOP["old"] - n * (H + GAP), "1.0", True)
        for n in range(new + wait):
            pod(d, x, TOP["new"] - n * (H + GAP), "2.0" if n < new else "2.0 준비 중", n < new)
        d.text(x + W / 2, 5.6, f"{old + new}", size=13, color=P["accent"], weight="bold")
        if not old:
            d.text(x + W / 2, TOP["old"] - 2.5, "0", size=10, color=P["dim"])
        if not new + wait:
            d.text(x + W / 2, TOP["new"] - 2.5, "0", size=10, color=P["dim"])


diagram("20-rollout-steps", draw, w=11, h=5.1, ymax=46)
