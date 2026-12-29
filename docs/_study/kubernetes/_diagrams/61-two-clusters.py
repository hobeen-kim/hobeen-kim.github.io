"""61장 4절: 클러스터마다 Argo CD가 같은 저장소를 당겨 가고, 손님은 DNS를 거쳐 운영 클러스터로 들어온다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(40, 36, 36, 9.5, P["brown"])
    d.text(58, 42.6, "Git 저장소", size=10.5)
    d.text(49, 38.6, "overlays/prod", size=9.5)
    d.text(67, 38.6, "overlays/test", size=9.5)

    for x, name, folder_x in ((22, "운영 클러스터", 49), (62, "시험 클러스터", 67)):
        d.box(x, 2, 36, 25, P["bg"])
        d.text(x + 2, 24.4, name, size=10.5, ha="left")
        d.box(x + 20, 15, 14, 6.4, P["purple"])
        d.text(x + 27, 18.2, "Argo CD", size=10)
        d.box(x + 2, 4, 13, 6.4, P["green"])
        d.text(x + 8.5, 7.2, "게이트웨이", size=10)
        d.box(x + 20, 4, 14, 6.4, P["blue"])
        d.text(x + 27, 7.2, "farm-api", size=10)
        d.arrow(x + 15.4, 7.2, x + 19.6, 7.2)
        d.arrow(x + 27, 14.7, x + 27, 10.7, color=P["violet"])
        d.arrow(x + 27, 21.7, folder_x, 35.7, color=P["violet"])

    d.text(41.5, 31.5, "당겨 간다", size=9.5, color=P["violet"])
    d.box(2, 17, 13, 7, P["gray"])
    d.text(8.5, 20.5, "손님", size=10)
    d.box(2, 3.7, 13, 7, P["green"])
    d.text(8.5, 7.2, "DNS", size=10)
    d.arrow(8.5, 16.7, 8.5, 11)
    d.arrow(15.4, 7.2, 23.6, 7.2)


diagram("61-two-clusters", draw, w=11, h=5, ymax=47)
