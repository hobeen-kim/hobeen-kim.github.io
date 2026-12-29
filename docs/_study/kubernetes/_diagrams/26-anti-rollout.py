"""26장 4절: 노드마다 하나를 꼭 지키게 하면 새 파드는 갈 곳이 없고 옛 파드는 끌 수 없다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    for x, name in ((36, "saessak-worker"), (69, "saessak-worker2")):
        d.box(x, 6, 29, 27, P["chip"])
        d.text(x + 14.5, 30, name, size=10.5)
        d.box(x + 4, 10, 21, 9, P["blue"])
        d.text(x + 14.5, 14.5, "옛 farm-api", size=10)
    d.box(2, 10, 20, 9, P["blue"], ec=P["orange"], lw=2.4)
    d.text(12, 14.5, "새 farm-api\n(Pending)", size=10)
    d.path([(12, 19.4), (12, 24.2), (39.4, 24.2)], color=P["orange"], ls="--")
    d.path([(12, 19.4), (12, 37.4), (83.5, 37.4), (83.5, 33.6)], color=P["orange"], ls="--")
    d.text(50.8, 24.2, "옛 파드가 있어 막힌다", size=9.5, color=P["orange"])
    d.path([(50.5, 9.6), (50.5, 2.6), (12, 2.6), (12, 9.6)], color=P["violet"])
    d.text(31, 4.4, "새 파드가 떠야 끌 수 있다", size=9.5, color=P["violet"])


diagram("26-anti-rollout", draw, w=11, h=4.5, ymax=40)
