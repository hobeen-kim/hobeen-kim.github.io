"""CH24 6절 갈라진 클러스터에서 한쪽이 물러나는 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 13, 14, 20, P["bg"], ec=P["accent"], lw=1.8)
    d.text(8.5, 23, "로드\n밸런서", size=10.6)
    for y, name, state in ((29.5, "node1", "스스로 대표"), (4.5, "node2", "스스로 대표")):
        d.box(38, y, 22, 12, P["purple"])
        d.text(49, y + 6, f"{name}\n({state})", size=10.6)
    d.arrow(16, 27, 37.5, 34.5)
    d.text(24.6, 35, "/health/ready 200", size=9.4)
    d.arrow(16, 19, 37.5, 11.5, color=P["orange"], ls="--")
    d.text(24.6, 10.6, "/health/ready 503\n(물러난다)", size=9.4, color=P["orange"])
    d.arrow(49, 29, 49, 25.4, color=P["orange"], ls="--")
    d.arrow(49, 17, 49, 20.8, color=P["orange"], ls="--")
    d.text(49, 23.1, "x", size=16, color=P["orange"], weight="bold")
    d.text(51.4, 23.1, "7800이 막혔다", size=9.4, color=P["orange"], ha="left")
    d.box(76, 11, 22.5, 24, P["chip"])
    d.text(87.2, 28.4, "DB의 jgroups_ping", size=10.2)
    d.text(87.2, 20.4, "node1  coord = t\nnode2  coord = t", size=10)
    d.arrow(60.5, 34.5, 75.5, 28, style="<|-|>")
    d.arrow(60.5, 11.5, 75.5, 18, style="<|-|>")


diagram("24-split-brain", draw, w=10.5, h=4.6, ymax=46)
