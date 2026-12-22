"""CH24 5절 다중 클러스터 v2 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 20, 13, 13, P["bg"], ec=P["accent"], lw=1.8)
    d.text(8, 26.5, "바깥\n로드밸런서", size=10.2)
    for y, dc, name in ((29, "데이터센터 1", "클러스터 site-a"), (3, "데이터센터 2", "클러스터 site-b")):
        d.box(28, y, 70.5, 21, P["chip"])
        d.text(30, y + 18.2, dc, size=10, color=P["dim"], ha="left")
        d.box(31, y + 2.2, 33, 13.4, P["bg"])
        d.text(47.5, y + 13, name, size=10.2)
        for x in (32.8, 48.6):
            d.box(x, y + 3.6, 13.6, 6.6, P["purple"])
            d.text(x + 6.8, y + 6.9, "노드", size=10)
    d.box(80, 32, 15.5, 12, P["bg"], ec=P["edge"])
    d.text(87.7, 38, "DB\n(쓰는 쪽)", size=10.2)
    d.box(80, 6, 15.5, 12, P["bg"], ec=P["edge"])
    d.text(87.7, 12, "DB\n(복제본)", size=10.2)
    d.arrow(15, 29.5, 30.5, 38)
    d.arrow(15, 23.5, 30.5, 13)
    d.text(18.6, 37.6, "/lb-check", size=9.2, color=P["dim"])
    d.arrow(64.5, 38, 79.5, 38)
    d.arrow(64.5, 13.5, 79.5, 33)
    d.arrow(87.7, 31.5, 87.7, 18.5, color=P["violet"])
    d.text(89, 26.4, "동기 복제", size=9.4, color=P["violet"], ha="left")


diagram("24-multi-cluster", draw, w=11, h=5.4, ymax=52)
