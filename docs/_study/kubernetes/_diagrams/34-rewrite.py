"""34장 2절: kube-proxy는 규칙만 적고, 패킷의 목적지는 노드의 커널이 바꾼다 (light/dark PNG)."""
from _common import diagram

PODS = [("10.244.1.63:8080", 33), ("10.244.1.68:8080", 20.5), ("10.244.2.39:8080", 8)]


def draw(d):
    P = d.P
    # 위: 규칙을 적는 길
    d.box(4, 48, 20, 8, P["purple"])
    d.text(14, 52, "API 서버", size=10.5)
    d.box(38, 48, 26, 8, P["chip"])
    d.text(51, 52, "kube-proxy", size=10.5)
    d.arrow(24.4, 52, 37.6, 52, ls="--")
    d.text(31, 54.2, "서비스와 목록", size=9, color=P["dim"])
    d.arrow(51, 47.6, 51, 36.6, ls="--")
    d.text(52.3, 42.6, "규칙을 적는다", size=9, color=P["dim"], ha="left")

    # 가운데: 패킷이 가는 길
    d.box(38, 12, 26, 24, P["green"])
    d.text(51, 31.6, "노드의 커널", size=10.5)
    d.box(40, 15, 22, 13, P["bg"])
    d.text(51, 21.5, "10.96.116.227:80이면\n셋 가운데 하나로\n목적지를 바꾼다", size=9)

    d.box(4, 18, 14, 11, P["blue"])
    d.text(11, 23.5, "box\n10.244.1.19", size=9.5)
    d.arrow(18.4, 25.6, 37.6, 25.6)
    d.text(28, 27.6, "10.96.116.227:80으로", size=8.8, color=P["dim"])
    d.arrow(37.6, 20.6, 18.4, 20.6, ls="--")
    d.text(28, 17.6, "10.96.116.227:80이\n보낸 것으로", size=8.8, color=P["dim"])

    for i, (addr, y) in enumerate(PODS):
        d.box(80, y, 17, 9, P["blue"])
        d.text(88.5, y + 4.5, f"farm-api\n{addr}", size=9)
    d.arrow(64.4, 27.2, 79.6, 38.6)
    d.arrow(79.6, 35.2, 64.4, 23.8, ls="--")
    d.text(69.5, 37, "10.244.1.63:8080으로", size=8.8, color=P["dim"])
    d.ax.plot([64.4, 79.4], [21, 24.4], color=P["edge"], lw=1.0, ls=":")
    d.ax.plot([64.4, 79.4], [18, 13], color=P["edge"], lw=1.0, ls=":")


diagram("34-rewrite", draw, w=10.5, h=6, ymax=58)
