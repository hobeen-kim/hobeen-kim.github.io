"""29장 1절: kubelet이 잰 값을 metrics-server가 모으고, HPA가 그것을 보고 디플로이먼트의 replicas를 고친다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 위: 숫자를 정하는 쪽
    d.box(3, 27, 22, 9, P["purple"])
    d.text(14, 31.5, "metrics-server\n(값을 모은다)", size=10.5)
    d.box(39, 27, 22, 9, P["purple"], ec=P["accent"], lw=2)
    d.text(50, 31.5, "HPA\n(몇 개일지 셈한다)", size=10.5)
    d.box(75, 27, 22, 9, P["purple"])
    d.text(86, 31.5, "디플로이먼트\nreplicas", size=10.5)
    d.arrow(25.4, 31.5, 38.6, 31.5, color=P["dim"], ls="--", lw=1.5)
    d.text(32, 33.6, "15초마다 읽는다", size=9.5, color=P["dim"])
    d.arrow(61.4, 31.5, 74.6, 31.5)
    d.text(68, 33.6, "고쳐 적는다", size=9.5, color=P["accent"])
    # 아래: 노드와 파드
    d.box(3, 3, 94, 14.5, P["chip"])
    d.text(8.5, 14.8, "노드", size=10, color=P["dim"])
    d.box(6, 5, 16, 7.5, P["purple"])
    d.text(14, 8.7, "kubelet", size=10.5)
    for i, x in enumerate((37, 57, 77)):
        d.box(x, 5, 17, 7.5, P["blue"])
        d.text(x + 8.5, 8.7, "farm-api", size=10.5)
    d.arrow(36.6, 8.7, 22.4, 8.7, color=P["dim"], ls="--", lw=1.5)
    d.text(29.5, 10.9, "쓴 CPU", size=9.5, color=P["dim"])
    d.arrow(14, 12.9, 14, 26.6, color=P["dim"], ls="--", lw=1.5)
    d.text(23, 21.8, "15초마다 모은다", size=9.5, color=P["dim"])
    d.arrow(86, 26.6, 86, 17.9)
    d.text(74, 21.8, "그만큼 띄우고 내린다", size=9.5, color=P["accent"])


diagram("29-hpa-loop", draw, w=11, h=4.4, ymax=38.5)
