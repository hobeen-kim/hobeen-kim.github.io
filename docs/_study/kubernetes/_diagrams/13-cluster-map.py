"""13장 1절: 컨트롤 플레인의 네 부품과 노드의 부품. 화살표는 먼저 말을 거는 쪽에서 나간다 (light/dark PNG)."""
from _common import diagram

PODS = {"saessak-worker": 1, "saessak-worker2": 2}    # 1절에서 파드를 지운 뒤의 자리


def worker(d, x, name):
    P = d.P
    d.box(x, 1.5, 37, 23.5, P["chip"])
    d.text(x + 35, 22.3, name, size=10, ha="right")
    d.box(x + 2, 13.5, 11, 6.2, P["bg"])
    d.text(x + 7.5, 16.6, "kubelet", size=10)
    d.box(x + 15.5, 13.5, 11, 6.2, P["green"])
    d.text(x + 21, 16.6, "kube-proxy", size=10)
    d.box(x + 2, 3.5, 11, 6.2, P["bg"])
    d.text(x + 7.5, 6.6, "containerd", size=10)
    d.arrow(x + 7.5, 13.2, x + 7.5, 10)
    n = PODS[name]
    for i in range(n):
        d.box(x + 17 + i * 9.7, 3.5, 8.6, 6.2, P["blue"])
        d.text(x + 21.3 + i * 9.7, 6.6, "farm-api", size=9)
    d.arrow(x + 13.3, 6.6, x + 16.7, 6.6)


def draw(d):
    P = d.P
    d.box(21, 31.5, 77.5, 24, P["chip"])
    d.text(96.5, 52.8, "saessak-control-plane", size=10, ha="right")
    d.box(48, 34, 19, 7, P["purple"], ec=P["accent"], lw=2.2)
    d.text(57.5, 37.5, "API 서버", size=11)
    d.box(24, 45.5, 16, 6.5, P["purple"])
    d.text(32, 48.8, "스케줄러", size=10.5)
    d.box(46, 45.5, 23, 6.5, P["purple"])
    d.text(57.5, 48.8, "컨트롤러 매니저", size=10.5)
    d.box(80, 34, 15, 7, P["brown"])
    d.text(87.5, 37.5, "etcd", size=11)
    d.arrow(35, 45.2, 49, 41.4)
    d.arrow(57.5, 45.2, 57.5, 41.4)
    d.arrow(67.4, 37.5, 79.6, 37.5)

    d.box(1.5, 34, 14.5, 7, P["gray"])
    d.text(8.8, 37.5, "소라\n(kubectl)", size=10)
    d.arrow(16.4, 37.5, 47.6, 37.5)

    worker(d, 21, "saessak-worker")
    worker(d, 61.5, "saessak-worker2")
    for x, hub in ((28.5, 50.5), (42, 54.5), (69, 60.5), (82.5, 64.5)):
        d.arrow(x, 20, hub, 33.7)


diagram("13-cluster-map", draw, w=11, h=6.3, ymax=57)
