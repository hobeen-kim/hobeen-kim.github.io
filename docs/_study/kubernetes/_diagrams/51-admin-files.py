"""51장 5절: admin.conf는 클러스터롤바인딩을 거쳐 힘을 얻고, super-admin.conf는 인가를 건너뛴다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 24, 22, 10, P["gray"])
    d.text(12.5, 29, "admin.conf\nkubeadm:cluster-admins", size=10)
    d.box(1.5, 5, 22, 10, P["gray"])
    d.text(12.5, 10, "super-admin.conf\nsystem:masters", size=10)

    d.box(33, 2, 45, 38, P["chip"])
    d.text(35, 37.4, "API 서버", size=11, ha="left")
    d.box(35, 5, 11, 29, P["purple"])
    d.text(40.5, 19.5, "인증", size=11)
    d.box(55, 24, 20, 10, P["purple"])
    d.text(65, 29, "인가: 클러스터롤바인딩\nkubeadm:cluster-admins", size=9)

    d.box(86, 5, 12.5, 29, P["chip"])
    d.text(92.25, 19.5, "클러스터의\n모든 것", size=10.5)

    d.arrow(23.9, 29, 34.6, 29)
    d.arrow(23.9, 10, 34.6, 10)
    d.arrow(46.4, 29, 54.6, 29)
    d.arrow(75.4, 29, 85.6, 29)
    d.text(65, 21.6, "지우면 여기서 막힌다", size=9.5, color=P["dim"])
    d.arrow(46.4, 10, 85.6, 10, color=P["orange"])
    d.text(65, 12.3, "인가를 건너뛴다", size=9.5, color=P["orange"])


diagram("51-admin-files", draw, w=11, h=4.8, ymax=42)
