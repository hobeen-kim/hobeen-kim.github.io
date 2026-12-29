"""60장 3절: 엔비언트에서는 노드마다 ztunnel 하나가 암호화를, 웨이포인트가 HTTP 규칙을 맡는다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    for x, name in ((2, "saessak-worker"), (62, "saessak-worker2")):
        d.box(x, 2.5, 36, 32, P["chip"])
        d.text(x + 18, 32, name, size=10)
    for x, y, name in ((4.5, 19, "farm-web"), (4.5, 5.5, "farm-db"), (80.5, 12, "farm-api")):
        d.box(x, y, 15, 9.5, P["blue"])
        d.text(x + 7.5, y + 4.75, name, size=10)
    for x in (26, 64):
        d.box(x, 5.5, 10, 23, P["green"])
        d.text(x + 5, 17, "ztunnel", size=10)
    d.box(39.5, 40, 21, 8, P["green"])
    d.text(50, 44, "웨이포인트\n(farm에 하나)", size=10)

    # HTTP 규칙이 필요한 길: farm-web이 farm-api를 부른다
    d.arrow(19.9, 23.8, 25.6, 23.8)
    d.arrow(36.4, 25, 46, 39.6)
    d.arrow(54, 39.6, 63.6, 25)
    d.arrow(74.4, 19, 80.1, 19)
    d.text(27.5, 40.5, "HTTP를 읽어야 하는\n규칙이 있을 때", size=9.5, color=P["accent"], ha="center")

    # 암호화만 하는 길: farm-api가 farm-db를 부른다
    d.arrow(80.1, 14.3, 74.4, 14.3, color=P["violet"])
    d.arrow(63.6, 10, 36.4, 10, color=P["violet"])
    d.arrow(25.6, 10, 19.9, 10, color=P["violet"])
    d.text(50, 12.8, "암호화와 신원 확인만", size=9.5, color=P["violet"])


diagram("60-ambient", draw, w=11, h=5.5, ymax=50)
