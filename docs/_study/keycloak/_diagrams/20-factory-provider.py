"""CH20 5절 Factory는 서버와 함께 살고 Provider는 요청과 함께 산다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.arrow(15, 3.4, 98, 3.4, color=P["edge"], lw=1.2)
    for x, t in ((20, "서버가 뜬다"), (94, "서버를 끈다")):
        d.text(x, 1.4, t, size=9.5, color=P["dim"]); d.ax.plot([x, x], [3.4, 33], color=P["edge"], lw=0.9, ls=(0, (3, 4)), zorder=0)
    d.text(8, 28.4, "Factory\n(서버에 하나)", size=10.5)
    d.box(20, 24.6, 74, 7.6, P["purple"]); d.text(57, 28.4, "EventForwarderFactory: 주소, 큐, 보내는 스레드를 갖고 있다", size=10.5)
    d.text(8, 12.6, "Provider\n(요청마다 하나)", size=10.5)
    for x, who in ((29, "민지의 로그인"), (50, "준호의 로그인"), (71, "소라의 로그인")):
        d.box(x, 9.2, 14, 6.8, P["blue"]); d.text(x + 7, 12.6, who, size=10)
        d.arrow(x + 3.5, 24.2, x + 3.5, 16.4, lw=1.4); d.text(x + 2.7, 20.3, "만든다", size=9, color=P["dim"], ha="right")
        d.arrow(x + 10.5, 16.4, x + 10.5, 24.2, lw=1.4, ls="--"); d.text(x + 11.3, 20.3, "큐에 넣는다", size=9, color=P["dim"], ha="left")


diagram("20-factory-provider", draw, w=10.5, h=3.9, ymax=34)
