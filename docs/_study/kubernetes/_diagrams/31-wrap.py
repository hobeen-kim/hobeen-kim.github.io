"""31장 3절: 길을 적어 두는 방식과 감싸는 방식에서 가운데 장비가 보는 것 (light/dark PNG)."""
from _common import diagram


def packet(d, x, y, w, h, src, dst, fc, body=None):
    P = d.P
    d.box(x, y, w, h, fc)
    d.text(x + 1.5, y + h - 2.6, f"출발 {src}", size=9, ha="left")
    d.text(x + 1.5, y + h - 5.4, f"목적 {dst}", size=9, ha="left")
    if body:
        d.text(x + 1.5, y + 2.2, body, size=9, color=P["text"], ha="left")


def draw(d):
    P = d.P
    rows = [(31, "길을 적어 둔다", "파드의 주소가\n어디 있는지\n알아야 한다"),
            (3, "감싸서 보낸다", "노드의 주소만\n알면 된다")]
    for y, title, need in rows:
        d.text(2, y + 23.2, title, size=11.5, ha="left", weight="bold")
        d.box(2, y + 5, 14, 11, P["chip"])
        d.text(9, y + 10.5, "보내는\n노드", size=10)
        d.box(84, y + 5, 14, 11, P["chip"])
        d.text(91, y + 10.5, "받는\n노드", size=10)
        d.box(62, y + 4, 15, 13, P["gray"], ec=P["accent"])
        d.text(69.5, y + 10.5, need, size=9)
        d.arrow(16.4, y + 10.5, 21.6, y + 10.5)
        d.arrow(56.4, y + 10.5, 61.6, y + 10.5)
        d.arrow(77.4, y + 10.5, 83.6, y + 10.5)
        d.text(69.5, y + 19.3, "가운데 장비", size=9, color=P["dim"])

    packet(d, 25, 36, 28, 11, "10.244.1.247", "10.244.2.201", P["blue"], "보낼 내용")
    d.box(22, 2.5, 34, 21.5, P["green"])
    d.text(23.5, 21.6, "출발 172.18.0.5  (노드)", size=9, ha="left")
    d.text(23.5, 18.8, "목적 172.18.0.2  (노드)", size=9, ha="left")
    packet(d, 25, 4.2, 28, 11, "10.244.1.247", "10.244.2.201", P["blue"], "보낼 내용")
    d.ax.plot([2, 98], [29.3, 29.3], color=P["edge"], lw=0.8, ls=":")


diagram("31-wrap", draw, w=10, h=5.7, ymax=57)
