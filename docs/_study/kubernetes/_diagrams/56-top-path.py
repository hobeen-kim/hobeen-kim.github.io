"""56장 1절: kubectl top의 값이 지나온 길 (light/dark PNG)."""
from _common import diagram


def node(d, y, name):
    P = d.P
    d.box(2, y, 41, 15, P["chip"])
    d.text(4, y + 12.6, name, size=10, color=P["dim"], ha="left")
    d.box(4.5, y + 2.4, 15, 7.4, P["blue"])
    d.text(12, y + 6.1, "파드의 cgroup", size=10.3)
    d.box(27, y + 2.4, 13.5, 7.4, P["gray"])
    d.text(33.75, y + 6.1, "kubelet", size=11)
    d.arrow(26.7, y + 6.1, 19.8, y + 6.1)


def draw(d):
    P = d.P
    node(d, 23, "saessak-worker")
    node(d, 3, "saessak-worker2")
    d.box(53, 15.5, 17, 10, P["blue"])
    d.text(61.5, 20.5, "metrics-server\n(마지막 값만)", size=10.5)
    d.path([(61.5, 25.9), (61.5, 29.1), (41, 29.1)])
    d.path([(61.5, 15.1), (61.5, 9.1), (41, 9.1)])
    d.text(62.6, 31.2, "15초마다 묻는다", size=9.5, color=P["dim"])
    d.box(77, 15.5, 10, 10, P["purple"])
    d.text(82, 20.5, "API\n서버", size=10.5)
    d.arrow(76.6, 20.5, 70.4, 20.5)
    d.box(77, 32, 21, 6.4, P["gray"])
    d.text(87.5, 35.2, "kubectl top", size=10.5)
    d.box(77, 2.6, 21, 6.4, P["purple"])
    d.text(87.5, 5.8, "HPA", size=10.5)
    d.arrow(82, 31.7, 82, 25.9)
    d.arrow(82, 9.3, 82, 15.1)


diagram("56-top-path", draw, w=11, h=4.8, ymax=41)
