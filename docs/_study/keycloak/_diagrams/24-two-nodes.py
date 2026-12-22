"""CH24 1절 두 노드가 나눠 갖는 것 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 17.5, 12.5, 11, P["gray"])
    d.text(7.7, 23, "브라우저,\n앱", size=10.4)
    d.box(22.5, 13, 13, 20, P["bg"], ec=P["accent"], lw=1.8)
    d.text(29, 23, "로드\n밸런서", size=10.6)
    d.arrow(14.5, 23, 22, 23)
    for y, name in ((27.5, "node1"), (3.5, "node2")):
        d.box(46, y, 25, 15, P["purple"])
        d.text(58.5, y + 12, name, size=11)
        d.box(47.8, y + 1.4, 21.4, 8.2, P["bg"])
        d.text(58.5, y + 5.4, "DB에서 읽은 사본\n로그인하는 도중의 상태", size=9.2)
    d.arrow(36, 26, 45.5, 33)
    d.arrow(36, 20, 45.5, 13)
    d.arrow(58.5, 27, 58.5, 19, style="<|-|>")
    d.text(60, 23, "포트 7800, 57800", size=9.2, color=P["dim"], ha="left")
    d.box(82, 11, 16.5, 24, P["chip"])
    d.text(90.2, 30.2, "DB", size=11.5)
    d.text(90.2, 21.4, "설정, 사용자\n로그인한 세션\n서로의 주소", size=9.8)
    d.arrow(71.5, 33, 81.5, 27, style="<|-|>")
    d.arrow(71.5, 13, 81.5, 19, style="<|-|>")


diagram("24-two-nodes", draw, w=11, h=4.8, ymax=46)
