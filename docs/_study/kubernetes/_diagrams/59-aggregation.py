"""59장 5절: API 서버가 스스로 답하는 그룹과 다른 서버로 넘기는 그룹 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    rows = [(33, "kubectl get deploy", "apps", False), (19, "kubectl get fr", "saessak.example", False),
            (5, "kubectl top pods", "metrics.k8s.io", True)]
    d.box(31, 1.5, 27, 47, P["chip"])
    d.text(44.5, 45.6, "API 서버", size=11)
    for y, cmd, grp, out in rows:
        d.box(1, y, 21, 8.4, P["gray"])
        d.text(11.5, y + 4.2, cmd, size=10)
        d.box(34, y, 21, 8.4, P["purple"], ec=P["accent"] if out else None, lw=2.4 if out else 1.4)
        d.text(44.5, y + 4.2, grp, size=10)
        d.arrow(22.6, y + 4.2, 33.4, y + 4.2)
    d.box(75, 25.5, 14, 9, P["brown"])
    d.text(82, 30, "etcd", size=10.5)
    d.arrow(55.6, 37.2, 74.4, 32)
    d.arrow(55.6, 23.2, 74.4, 28)
    d.text(66, 37.4, "저장한 것을 읽는다", size=9.4, color=P["dim"])
    d.box(73, 5, 18, 8.4, P["blue"])
    d.text(82, 9.2, "metrics-server", size=10.2)
    d.arrow(55.6, 9.2, 72.4, 9.2)
    d.text(65.4, 11.6, "그대로 넘긴다", size=9.4, color=P["dim"])


diagram("59-aggregation", draw, w=11, h=4.8, ymax=50)
