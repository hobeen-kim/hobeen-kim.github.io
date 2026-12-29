"""22장 1절: 수만 정해 띄우면 한 노드의 로그를 읽을 파드가 없을 수 있고, 데몬셋은 노드마다 하나씩 둔다 (light/dark PNG)."""
from _common import diagram


def node(d, x, name, agents, unread=False):
    P = d.P
    d.box(x, 1.5, 22, 33, P["chip"])
    d.text(x + 11, 32, name, size=10)
    d.box(x + 2, 22.5, 18, 6, P["blue"])
    d.text(x + 11, 25.5, "farm-api", size=9.5)
    d.box(x + 2, 12.5, 18, 6, P["brown"])
    d.text(x + 11, 15.5, "로그 폴더", size=9.5)
    d.arrow(x + 11, 22.1, x + 11, 18.9)
    if unread:
        d.text(x + 11, 6, "읽을 파드가 없다", size=9.5, color=P["orange"])
        return
    w = 18 if agents == 1 else 8.4
    for i in range(agents):
        left = x + 2 + i * 9.6
        d.box(left, 3, w, 6, P["blue"], ec=P["accent"], lw=2.2)
        d.text(left + w / 2, 6, "log-agent" if agents == 1 else "log-\nagent", size=9.5 if agents == 1 else 8.5)
        d.arrow(left + w / 2, 12.1, left + w / 2, 9.4)


def draw(d):
    d.text(24.5, 38.5, "둘을 띄우라고만 하면", size=11.5)
    node(d, 1.5, "saessak-worker", 2)
    node(d, 25.5, "saessak-worker2", 0, unread=True)
    d.text(75.5, 38.5, "노드마다 하나씩 띄우라고 하면", size=11.5)
    node(d, 52.5, "saessak-worker", 1)
    node(d, 76.5, "saessak-worker2", 1)


diagram("22-one-per-node", draw, w=11, h=4.6, ymax=41)
