"""13장 5절: 컨트롤 플레인이 멈추면 바꾸는 길은 끊기지만 요청이 지나는 길은 남는다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def draw(d):
    P = d.P
    # 바꾸는 길
    d.box(1.5, 29, 15, 8, P["gray"])
    d.text(9, 33, "소라\n(kubectl)", size=10)
    d.ax.add_patch(FancyBboxPatch((41, 29), 38, 8, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.4,
                                  edgecolor=P["orange"], facecolor=P["bg"], linestyle=(0, (4, 3))))
    d.text(60, 33, "컨트롤 플레인 (멈춤)", size=10.5, color=P["dim"])
    d.arrow(17, 33, 40.4, 33, color=P["orange"], ls="--")
    d.text(28.5, 35.4, "배포, 늘리기, 조회", size=9.5, color=P["orange"])
    d.arrow(60, 28.6, 60, 23.4, color=P["orange"], ls="--")
    d.text(61.5, 26, "새로 시키는 일이 없다", size=9.5, color=P["orange"], ha="left")

    # 요청이 지나는 길
    d.box(24, 1.5, 74.5, 21.5, P["chip"])
    d.text(96.5, 20.2, "워커 노드", size=10, ha="right")
    d.box(1.5, 5, 15, 8, P["gray"])
    d.text(9, 9, "요청\nhttp://farm-api", size=10)
    d.box(28, 5, 20, 8, P["green"])
    d.text(38, 9, "kube-proxy가\n깔아 둔 규칙", size=10)
    d.box(64, 5, 20, 8, P["blue"])
    d.text(74, 9, "farm-api 파드", size=10)
    d.arrow(17, 9, 27.6, 9)
    d.arrow(48.4, 9, 63.6, 9)
    d.box(64, 16, 20, 4.8, P["bg"])
    d.text(74, 18.5, "kubelet", size=10)
    d.arrow(74, 15.7, 74, 13.4)
    d.text(62.6, 18.5, "컨테이너가 죽으면 다시 시작", size=9.5, color=P["dim"], ha="right")


diagram("13-two-paths", draw, w=11, h=4.3, ymax=38.5)
