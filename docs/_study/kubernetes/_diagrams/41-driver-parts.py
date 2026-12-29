"""41장 1절: CSI 드라이버는 클러스터에 한 벌, 노드마다 한 벌로 나뉘고 사이드카가 대신 API 서버를 본다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(36, 46, 28, 8, P["purple"])
    d.text(50, 50, "API 서버", size=10.5)

    d.box(1, 5, 58, 33, P["chip"])
    d.text(30, 35.2, "클러스터에 한 벌 (디플로이먼트)", size=10, color=P["dim"])
    for i, label in enumerate(("provisioner\n(만들기)", "attacher\n(붙이기)", "resizer\n(늘리기)", "snapshotter\n(찍기)")):
        x = 3 + i * 13.8
        d.box(x, 22, 12.6, 9, P["blue"])
        d.text(x + 6.3, 26.5, label, size=9)
        d.arrow(x + 6.3, 21.6, x + 6.3, 16.4)
    d.box(3, 8, 54, 8, P["brown"], ec=P["accent"], lw=2)
    d.text(30, 12, "CSI 드라이버: 저장소에 시킨다", size=10)

    d.box(65, 5, 34, 33, P["chip"])
    d.text(82, 35.2, "노드마다 (데몬셋과 kubelet)", size=10, color=P["dim"])
    d.box(67, 22, 12, 9, P["blue"])
    d.text(73, 26.5, "node-driver-\nregistrar", size=9)
    d.box(86, 22, 11, 9, P["purple"])
    d.text(91.5, 26.5, "kubelet", size=9.8)
    d.arrow(79.4, 26.5, 85.6, 26.5)
    d.text(82.5, 29, "알린다", size=9, color=P["dim"])
    d.arrow(91.5, 21.6, 91.5, 16.4)
    d.box(67, 8, 30, 8, P["brown"], ec=P["accent"], lw=2)
    d.text(82, 12, "CSI 드라이버: 마운트한다", size=10)

    d.arrow(43, 45.6, 30, 38.5, ls="--")
    d.arrow(57, 45.6, 82, 38.5, ls="--")
    d.text(33.5, 42.8, "할 일을 지켜본다", size=9, color=P["dim"], ha="right")


diagram("41-driver-parts", draw, w=11.5, h=5.4, ymax=56)
