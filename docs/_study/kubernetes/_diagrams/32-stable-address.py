"""32장 2절: 배포하면 파드의 주소는 모두 바뀌지만 서비스의 주소는 그대로다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

SVC = "10.96.166.63"
OLD = "10.244.2.79"
# 패널: 제목, 왼쪽 끝, 파드(주소, 살아 있는가)
PANELS = [
    ("배포 전", 1, [(OLD, True), ("10.244.1.117", True), ("10.244.1.116", True)]),
    ("배포 뒤", 51.5, [(OLD, False), ("10.244.1.119", True), ("10.244.2.81", True), ("10.244.1.120", True)]),
]
W = 47.5


def draw(d):
    P = d.P
    for title, x0, pods in PANELS:
        d.box(x0, 1, W, 45, P["chip"])
        d.text(x0 + 2, 43, title, size=11, ha="left")
        cx = x0 + W / 2 + 4
        d.box(cx - 9, 35.5, 18, 6, P["blue"])
        d.text(cx, 38.5, "farm-web", size=10.5)
        d.box(cx - 12, 20, 24, 8, P["green"], ec=P["accent"], lw=2.2)
        d.text(cx, 24, f"서비스 farm-api\n{SVC}", size=10.5)
        d.arrow(cx, 35.1, cx, 28.5)
        n = len(pods)
        bw = (W - 3 - (n - 1) * 1.2) / n
        for i, (ip, alive) in enumerate(pods):
            x = x0 + 1.5 + i * (bw + 1.2)
            mid = x + bw / 2
            if alive:
                d.box(x, 4, bw, 8, P["blue"])
                d.text(mid, 8, f"파드\n{ip}", size=9)
                d.arrow(cx + (mid - cx) * 0.25, 19.6, mid, 12.5, lw=1.5)
            else:
                d.ax.add_patch(Rectangle(
                    (x, 4), bw, 8, facecolor="none", edgecolor=P["orange"], lw=1.4, ls="--"))
                d.text(mid, 8, f"없음\n{ip}", size=9, color=P["orange"])
            if i == 0:
                d.path([(cx - 9.4, 38.5), (mid, 38.5), (mid, 12.5)], color=P["orange"], lw=1.6, ls="--")
                d.text(mid + 1, 31.5, "주소로\n바로", size=9, color=P["orange"], ha="left")


diagram("32-stable-address", draw, w=11, h=5.2, ymax=47)
