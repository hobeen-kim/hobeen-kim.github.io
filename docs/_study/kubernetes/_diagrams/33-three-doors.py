"""33장 2절: 서비스의 종류는 안쪽 것을 품으며 바깥으로 한 겹씩 넓어진다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 21, 12, 8, P["gray"])
    d.text(7, 25, "손님\n172.18.0.6", size=9.5)
    d.box(19, 21, 15, 8, P["green"])
    d.text(26.5, 25, "로드밸런서\n172.18.0.7:80", size=9.5)
    d.arrow(13.4, 25, 18.7, 25)
    for name, y in (("saessak-worker", 33), ("saessak-worker2", 17)):
        d.box(41, y - 4, 19, 8, P["chip"])
        d.text(50.5, y, f"{name}\n:30080", size=9.5)
        d.arrow(34.4, 25 + (y - 25) * 0.25, 40.7, y)
        d.arrow(60.4, y, 66.7, 25 + (y - 25) * 0.25)
    d.box(67, 21, 14, 8, P["green"])
    d.text(74, 25, "서비스 규칙\n10.96.110.25:80", size=9)
    for y in (33, 17):
        d.box(87.5, y - 4, 11.5, 8, P["blue"])
        d.text(93.2, y, "farm-web\n파드 :80", size=9.5)
        d.arrow(81.4, 25 + (y - 25) * 0.25, 87.2, y)
    for x, label, y in ((67, "ClusterIP", 9), (41, "NodePort", 5.5), (19, "LoadBalancer", 2)):
        d.ax.plot([x, 99], [y, y], color=P["accent"], lw=2.2)
        d.ax.plot([x, x], [y - 0.8, y + 0.8], color=P["accent"], lw=2.2)
        d.ax.plot([99, 99], [y - 0.8, y + 0.8], color=P["accent"], lw=2.2)
        d.text(x - 1.2, y, label, size=9.5, ha="right")


diagram("33-three-doors", draw, w=11, h=4.4, ymax=40)
