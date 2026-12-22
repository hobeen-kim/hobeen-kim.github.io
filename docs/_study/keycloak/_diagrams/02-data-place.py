"""CH02 6절 띄운 방법에 따라 자료가 놓이는 자리 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def container(x, y, w, h, name):
        d.box(x, y, w, h, P["bg"], lw=1.4)
        d.text(x + 2, y + h - 3, name, size=10.2, color=P["dim"], ha="left")

    d.text(20, 38.6, "docker run으로 띄운 것", size=11.5)
    container(2, 5, 36, 31, "컨테이너 keycloak")
    d.box(8, 20.5, 24, 8.5, P["purple"])
    d.text(20, 24.75, "Keycloak", size=11.5)
    d.box(8, 8, 24, 8.5, P["chip"], ec=P["accent"], lw=2.2)
    d.text(20, 12.25, "H2 파일\n(사용자, 앱, 설정)", size=10.4)
    d.arrow(20, 20, 20, 17, color=P["edge"], lw=1.6)

    d.text(72, 38.6, "compose로 띄운 것", size=11.5)
    container(46, 19.5, 24, 16.5, "컨테이너 keycloak")
    d.box(49, 21.8, 18, 8.5, P["purple"])
    d.text(58, 26, "Keycloak", size=11.5)
    container(74, 19.5, 24, 16.5, "컨테이너 db")
    d.box(77, 21.8, 18, 8.5, P["chip"])
    d.text(86, 26, "PostgreSQL", size=11)
    d.arrow(70.4, 26, 73.6, 26, color=P["edge"], lw=1.6)
    d.box(74, 5, 24, 8.5, P["chip"], ec=P["accent"], lw=2.2)
    d.text(86, 9.25, "볼륨 db-data\n(사용자, 앱, 설정)", size=10.4)
    d.arrow(86, 19, 86, 14, color=P["edge"], lw=1.6)
    d.ax.plot([42, 42], [4, 39], color=P["edge"], lw=1.0, ls=":", zorder=1)


diagram("02-data-place", draw, w=10.2, h=4.2, ymax=41.2)
