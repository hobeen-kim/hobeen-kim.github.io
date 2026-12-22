"""파드 하나에서 노드로, 노드에서 클러스터와 클라우드로 번지는 길 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 11.6, 97, 36.6, P["chip"])
    d.text(4, 45.4, "클러스터", size=11.4, weight="bold", ha="left")
    d.box(4, 13.8, 48, 28.8, P["gray"])
    d.text(6.5, 40.0, "노드", size=11.4, weight="bold", ha="left")

    d.box(6.5, 22.2, 14, 9.6, P["brown"], ec=P["orange"], lw=2)
    d.text(13.5, 27.0, "뚫린 파드", size=10.8)

    for y, name in ((33.0, "다른 파드의\n토큰과 비밀값"), (24.2, "kubelet의\n자격 증명"), (15.4, "노드의\n클라우드 역할")):
        d.box(35, y, 15, 7.2, P["purple"])
        d.text(42.5, y + 3.6, name, size=10.2)
    d.arrow(20.9, 29.6, 34.6, 36.4, color=P["orange"])
    d.arrow(20.9, 27.8, 34.6, 27.8, color=P["orange"])
    d.arrow(20.9, 24.4, 34.6, 19.0, color=P["orange"], ls="--")
    d.text(19.6, 36.4, "특권 설정,\n커널의 구멍", size=10)
    d.text(23.4, 18.8, "메타데이터", size=10)

    d.box(58, 25.4, 14.5, 10, P["purple"])
    d.text(65.25, 30.4, "클러스터의\n관리 서버", size=10.6)
    d.arrow(50.4, 35.4, 57.6, 32.4, color=P["orange"])
    d.arrow(50.4, 27.8, 57.6, 29.0, color=P["orange"])
    d.box(80.5, 25.4, 15.5, 10, P["blue"])
    d.text(88.25, 30.4, "다른 노드와\n모든 앱", size=10.6)
    d.arrow(72.9, 30.4, 80.1, 30.4, color=P["orange"])

    d.box(70, 1.2, 28.5, 6.6, P["green"])
    d.text(84.25, 4.5, "클라우드의 저장소와 자료", size=10.6)
    d.ax.plot([50.4, 84.25], [19.0, 19.0], color=P["orange"], lw=1.8, ls="--", zorder=3)
    d.arrow(84.25, 19.0, 84.25, 8.2, color=P["orange"], ls="--")


diagram("16-pod-node-cluster", draw, w=11, h=4.9, ymax=49)
