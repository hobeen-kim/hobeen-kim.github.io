"""27장 3절: 노드가 멈춘 뒤 50초에 표시가 붙고, 다시 300초를 견딘 다음 파드가 옮겨진다 (light/dark PNG)."""
from _common import diagram

T = {0: 9, 50: 35, 350: 86}


def draw(d):
    P = d.P
    y = 14
    d.box(T[0], y - 1.6, T[50] - T[0], 3.2, P["brown"], ec=P["orange"])
    d.box(T[50], y - 1.6, T[350] - T[50], 3.2, P["green"])
    d.text((T[0] + T[50]) / 2, y, "50초", size=10)
    d.text((T[50] + T[350]) / 2, y, "톨러레이션이 견디는 300초", size=10)
    d.arrow(T[350], y, 99, y)
    marks = [(T[0], "0초", "노드가 멈춘다"),
             (T[50], "50초", "노드가 NotReady가 되고\n테인트가 붙는다"),
             (T[350], "350초", "파드를 지우고\n다른 노드에 새로 띄운다")]
    for x, t, what in marks:
        d.ax.plot([x, x], [y - 3, y + 4.2], color=P["dim"], lw=1.4)
        d.text(x, y + 6, t, size=11)
        d.text(x, y + 10.2, what, size=10)
    d.text((T[0] + T[50]) / 2, 6.4, "멈춘 노드의 파드로 간\n요청은 답이 없다", size=10, color=P["orange"])
    d.text((T[50] + T[350]) / 2, 6.4, "서비스가 멈춘 노드의 파드를 뺐다\n남은 파드가 요청을 나눠 받는다", size=10, color=P["dim"])
    d.text(93.5, 6.4, "수가 다시\n찬다", size=10, color=P["dim"])


diagram("27-node-down", draw, w=11, h=3.3, ymax=29)
