"""CH75 2절 DNS의 계층: 루트, 최상위 도메인, 새싹농장의 존과 맡은 서버 (light/dark PNG)."""
from _common import diagram

ROWS = [
    # (y, 높이, 층의 이름, 맡은 서버)
    (40.5, 9, "루트", "루트 서버\n(a부터 m까지)"),
    (27.5, 9, "최상위 도메인", "example을 맡은\n서버"),
    (3.0, 20.5, "saessak.example 존", "ns, ns2\n(새싹농장)"),
]


def draw(d):
    P = d.P
    for y, h, name, server in ROWS:
        d.box(1, y, 98, h, P["chip"])
        d.text(3, y + h - 2.2, name, size=11, color=P["accent"], ha="left", weight="bold")
        d.box(80, y + h / 2 - 3.3, 17.5, 6.6, P["blue"])
        d.text(88.75, y + h / 2, server, size=10.5)
    d.text(88.75, 51.3, "답을 가진 서버", size=10.5, color=P["dim"])

    def node(x, y, s, color="gray", w=11, ec=None):
        d.box(x - w / 2, y - 2.3, w, 4.6, P[color], ec=ec, lw=2.2 if ec else 1.4)
        d.text(x, y, s, size=11.5)

    def link(x1, y1, x2, y2, hot=False):
        d.ax.plot([x1, x2], [y1, y2], color=P["accent"] if hot else P["edge"], lw=2.4 if hot else 1.3, zorder=2)

    hot = P["accent"]
    link(46, 42.7, 46, 33.8, True)
    link(46, 42.7, 30, 33.8)
    link(46, 42.7, 62, 33.8)
    link(46, 29.2, 46, 21.0, True)
    link(46, 16.4, 28, 9.8, True)
    for x in (41, 54, 67):
        link(46, 16.4, x, 9.8)
    node(46, 45, "점(.)", ec=hot, w=9)
    node(30, 31.5, "com")
    node(46, 31.5, "example", ec=hot)
    node(62, 31.5, "kr")
    node(46, 18.7, "saessak", ec=hot)
    node(28, 7.5, "www", ec=hot)
    for x, s in ((41, "api"), (54, "mail"), (67, "ns")):
        node(x, 7.5, s)


diagram("75-dns-tree", draw, w=10.5, h=5.6, ymax=53)
