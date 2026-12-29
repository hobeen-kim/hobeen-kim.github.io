"""31장 3절: 다른 노드의 파드까지 세 걸음. 주소는 끝까지 바뀌지 않는다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    for x, name in ((3, "saessak-worker2"), (57, "saessak-worker")):
        d.box(x, 14, 40, 36, P["chip"])
        d.text(x + 2, 47.6, name, size=10.5, ha="left")

    # 왼쪽 노드: 보내는 파드와 길의 표
    d.box(8, 34.5, 30, 9.5, P["blue"])
    d.text(23, 39.3, "box\n10.244.1.247", size=10.5)
    d.box(6, 17.5, 34, 9, P["green"])
    d.text(23, 22, "10.244.2.0/24는\n172.18.0.2로", size=10)
    d.arrow(23, 34.1, 23, 26.9)

    # 오른쪽 노드
    d.box(62, 34.5, 30, 9.5, P["blue"])
    d.text(77, 39.3, "farm-web\n10.244.2.201", size=10.5)
    d.box(60, 17.5, 34, 9, P["green"])
    d.text(77, 22, "10.244.2.201은\n그 파드의 가상 랜선으로", size=10)
    d.arrow(77, 26.9, 77, 34.1)

    # 노드 사이
    d.path([(23, 17.1), (23, 7), (77, 7), (77, 17.1)])
    d.text(50, 9.2, "노드끼리 이어진 네트워크", size=9.5, color=P["dim"])
    d.text(25, 11, "172.18.0.5", size=9, color=P["dim"], ha="left")
    d.text(75, 11, "172.18.0.2", size=9, color=P["dim"], ha="right")
    d.box(33, 1.2, 34, 4.4, P["bg"], ec=P["accent"])
    d.text(50, 3.4, "출발 10.244.1.247   목적 10.244.2.201", size=9)

    for n, x, y in (("1", 25.5, 30.5), ("2", 79.5, 11), ("3", 79.5, 30.5)):
        d.ax.text(x, y, n, fontsize=9, color=P["bg"], ha="center", va="center", zorder=8, fontweight="bold",
                  bbox=dict(boxstyle="circle,pad=0.3", fc=P["accent"], ec="none"))


diagram("31-two-nodes", draw, w=10, h=5.2, ymax=52)
