"""49장 5절: 제자리에서 올리는 방식과 새 노드로 갈아 끼우는 방식 (light/dark PNG)."""
from _common import diagram

W, H = 21, 7.4
XS = (13, 39.5, 66)


def draw(d):
    P = d.P

    def node(x, y, text, color="chip", ec=None, lw=1.4):
        d.box(x, y, W, H, P[color], ec=ec, lw=lw)
        d.text(x + W / 2, y + H / 2, text, size=10)

    d.text(50, 44.2, "제자리에서 올리기", size=11.5)
    y = 33
    node(XS[0], y, "노드 A\n1.37, 파드가 있다", "blue")
    node(XS[1], y, "노드 A\n비우고 kubelet을 바꾼다", ec=P["orange"], lw=2.4)
    node(XS[2], y, "노드 A\n1.38, 다시 받는다", "blue", ec=P["accent"], lw=2.4)
    for a in (0, 1):
        d.arrow(XS[a] + W + 0.8, y + H / 2, XS[a + 1] - 0.8, y + H / 2)

    d.text(50, 25.6, "새 노드로 갈아 끼우기", size=11.5)
    top, low = 14.4, 3
    node(XS[0], low, "노드 A\n1.37, 파드가 있다", "blue")
    node(XS[1], top, "노드 B\n1.38, 새로 붙인다", ec=P["accent"], lw=2.4)
    node(XS[1], low, "노드 A\n비운다", ec=P["orange"], lw=2.4)
    node(XS[2], top, "노드 B\n1.38, 파드가 있다", "blue", ec=P["accent"], lw=2.4)
    node(XS[2], low, "노드 A\n지운다")
    d.arrow(XS[0] + W + 0.8, low + H / 2, XS[1] - 0.8, low + H / 2)
    d.arrow(XS[1] + W + 0.8, low + H / 2, XS[2] - 0.8, low + H / 2)
    d.arrow(XS[1] + W + 0.8, top + H / 2, XS[2] - 0.8, top + H / 2)


diagram("49-replace", draw, w=11, h=4.9, ymax=47)
