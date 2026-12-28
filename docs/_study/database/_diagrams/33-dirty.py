"""33장 4절: 고칠 때는 메모리의 페이지만 고치고 로그를 디스크에 적는다. 페이지는 나중에 모아서 옮긴다."""
from _common import diagram, badge


def draw(d):
    P = d.P
    d.box(1, 23.3, 19, 9, P["gray"])
    d.text(10.5, 27.8, "UPDATE\nCOMMIT", size=11)

    d.box(33, 21, 64, 16, P["chip"])
    d.text(35, 34.6, "메모리", size=11, ha="left")
    d.box(37, 23.5, 22, 8.6, P["blue"], ec=P["orange"], lw=2.6)
    d.text(48, 27.8, "94번 페이지\n(더티 페이지)", size=10.5)

    d.box(33, 1, 64, 12.5, P["gray"])
    d.text(35, 11.3, "디스크", size=11, ha="left")
    d.box(37, 2.4, 22, 7, P["blue"])
    d.text(48, 5.9, "94번 페이지\n(고치기 전)", size=10.5)
    d.box(71, 2.4, 22, 7, P["brown"])
    d.text(82, 5.9, "로그\n(끝에 이어 적는다)", size=10.5)

    d.arrow(20.3, 27.8, 36.6, 27.8, lw=2.2)
    badge(d, 26.5, 27.8, 1)
    d.path([(59.4, 27.8), (82, 27.8), (82, 9.8)], lw=2.2)
    badge(d, 82, 17.2, 2)
    d.text(84.2, 17.2, "커밋할 때", size=10.5, ha="left")
    d.arrow(48, 23.1, 48, 9.8, lw=2.0, ls="--")
    badge(d, 48, 17.2, 3)
    d.text(50.2, 17.2, "나중에 모아서", size=10.5, ha="left")


diagram("33-dirty", draw, w=10, h=3.8, xmax=100, ymax=38)
