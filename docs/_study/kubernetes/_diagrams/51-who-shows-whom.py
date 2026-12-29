"""51장 1절: 클러스터 안에서 거는 쪽이 받는 쪽에 내미는 인증서 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(33, 16, 65.5, 33, P["chip"])
    d.text(35, 46.6, "컨트롤 플레인 노드", size=11, ha="left")

    d.box(45, 21, 17, 11, P["purple"])
    d.text(53.5, 26.5, "API 서버\napiserver.crt", size=10.5)
    d.box(82, 21, 14, 11, P["brown"])
    d.text(89, 26.5, "etcd\netcd/server.crt", size=10)
    d.box(41, 38.5, 25, 6, P["purple"])
    d.text(53.5, 41.5, "컨트롤러 매니저, 스케줄러", size=10)

    d.box(1.5, 21, 15, 11, P["gray"])
    d.text(9, 26.5, "소라의\nkubectl", size=10.5)
    d.box(41, 1, 25, 7.5, P["chip"])
    d.text(53.5, 4.75, "워커 노드의 kubelet", size=10.5)

    d.arrow(16.9, 26.5, 44.6, 26.5)
    d.text(24.8, 28.8, "admin.conf", size=9.5, color=P["dim"])
    d.arrow(53.5, 38.1, 53.5, 32.4)
    d.text(54.6, 35.3, "controller-manager.conf, scheduler.conf", size=9.5, color=P["dim"], ha="left")
    d.arrow(62.4, 26.5, 81.6, 26.5)
    d.text(72, 28.8, "apiserver-etcd-client", size=9.5, color=P["dim"])
    d.arrow(49, 8.9, 49, 20.6)
    d.text(47.8, 12.4, "kubelet-client-current.pem", size=9.5, color=P["dim"], ha="right")
    d.arrow(58, 20.6, 58, 8.9)
    d.text(59.2, 12.4, "apiserver-kubelet-client", size=9.5, color=P["dim"], ha="left")


diagram("51-who-shows-whom", draw, w=11.5, h=5.8, ymax=50)
