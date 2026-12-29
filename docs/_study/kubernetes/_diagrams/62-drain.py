"""62장 4절: 노드를 비우면 앱은 옆 노드에 새로 뜨고, farm-db-0은 디스크가 있는 노드로만 갈 수 있어 기다린다 (light/dark PNG)."""
from _common import diagram

ROWS = (32, 26, 20, 14)


def node(d, x, name, pods, closed=False, disk=False):
    P = d.P
    d.box(x, 9, 20.5, 33, P["chip"], ec=P["orange"] if closed else None)
    d.text(x + 10.25, 39.3, name, size=9.5, color=P["dim"])
    for y, pod in zip(ROWS, pods):
        d.box(x + 2, y, 16.5, 4.8, P["blue"])
        d.text(x + 10.25, y + 2.4, pod, size=10)
    if disk:
        d.box(x + 2, 10.8, 16.5, 4.8, P["brown"])
        d.text(x + 10.25, 13.2, "디스크", size=10)


def draw(d):
    P = d.P
    d.text(23, 45.5, "비우기 전", size=11)
    node(d, 1, "saessak-worker", ("farm-api", "farm-web"))
    node(d, 24.5, "saessak-worker2", ("farm-api", "farm-web", "farm-db-0"), disk=True)
    d.arrow(34.75, 19.6, 34.75, 16)

    d.text(76.5, 45.5, "saessak-worker2를 비운 뒤", size=11)
    node(d, 54, "saessak-worker", ("farm-api", "farm-web", "farm-api", "farm-web"))
    node(d, 78, "saessak-worker2 (막아 둠)", (), closed=True, disk=True)
    d.box(80, 0.8, 16.5, 4.8, P["bg"], ec=P["orange"])
    d.text(88.25, 3.2, "farm-db-0", size=10)
    d.text(78.4, 3.2, "Pending: 갈 수 있는 노드가 없다", size=9.5, ha="right", color=P["orange"])
    d.arrow(88.25, 6, 88.25, 10.4, color=P["orange"])


diagram("62-drain", draw, w=12, h=5.2, ymax=47.5)
