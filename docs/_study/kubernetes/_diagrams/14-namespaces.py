"""14장 3절: 네임스페이스 둘에 같은 이름의 앱이 있고, 이름만 부르면 자기 방, 점을 붙이면 다른 방의 서비스가 답한다 (light/dark PNG)."""
from _common import diagram


def room(d, x, w, name, version, svc_x, pod_x):
    P = d.P
    d.box(x, 16.5, w, 24, P["chip"])
    d.text(x + w / 2, 37.4, f"네임스페이스 {name}", size=11)
    d.box(svc_x, 20, 13, 13, P["green"])
    d.text(svc_x + 6.5, 26.5, "서비스\nfarm-api", size=10)
    d.box(pod_x, 20, 13, 13, P["blue"])
    d.text(pod_x + 6.5, 26.5, f"파드 셋\nfarm-api:{version}", size=10)


def draw(d):
    P = d.P
    d.box(1, 1, 98, 46.5, P["bg"])
    d.text(4, 44.4, "클러스터 saessak", size=11, ha="left")

    room(d, 3.5, 42, "farm-dev", "1.0", svc_x=5.5, pod_x=30.5)
    room(d, 60.5, 36, "farm", "2.0", svc_x=62.5, pod_x=81.5)

    # farm-dev의 파드가 부른다
    d.arrow(30, 26.5, 19, 26.5)
    d.text(24.5, 28.8, "http://farm-api", size=9.5, color=P["dim"])
    d.arrow(44, 26.5, 62, 26.5)
    d.text(53, 28.8, "http://farm-api.farm", size=9.5, color=P["dim"])
    d.arrow(76, 26.5, 81, 26.5)

    d.text(5, 8.9, "어느 방에도\n들지 않는다", size=10, color=P["dim"], ha="left")
    for x, label in ((19, "노드 셋"), (45.5, "네임스페이스"), (72, "PV (디스크)")):
        d.box(x, 5, 24.5, 7.8, P["gray"])
        d.text(x + 12.25, 8.9, label, size=10)


diagram("14-namespaces", draw, w=11, h=5.3, ymax=48.5)
