"""2장 5절: 터미널은 컨테이너 안의 mysql을 빌려 쓰고, 자바 프로그램은 열어 둔 3306번 포트로 들어가는 두 길 (light/dark PNG)."""
from _common import badge, diagram


def draw(d):
    P = d.P
    # 내 컴퓨터
    d.box(1, 1.2, 98, 33.2, P["bg"], lw=1.2)
    d.ax.patches[-1].set_zorder(0.1)
    d.text(3, 32, "내 컴퓨터", size=10.5, color=P["dim"], ha="left")

    # 컨테이너
    d.box(48, 3.4, 48.6, 25.6, P["chip"], lw=1.4)
    d.ax.patches[-1].set_zorder(0.2)
    d.text(50, 26.6, "컨테이너 shop-mysql", size=10.5, ha="left")

    d.box(3.6, 17.6, 26, 6.6, P["gray"])
    d.text(16.6, 20.9, "터미널\n(docker exec … mysql)", size=9.5)
    d.box(3.6, 5.4, 26, 6.6, P["gray"])
    d.text(16.6, 8.7, "FirstQuery.java\n(JDBC 드라이버)", size=9.5)

    d.box(54, 17.6, 12, 6.6, P["gray"])
    d.text(60, 20.9, "mysql", size=10.5)
    d.box(74, 5.4, 19, 18.8, P["purple"])
    d.text(83.5, 15.8, "mysqld", size=11)
    d.text(83.5, 12.6, "3306번", size=9.5)

    # 1: 컨테이너 안의 클라이언트를 빌린다
    d.arrow(30.2, 20.9, 53.4, 20.9)
    badge(d, 32.4, 20.9, 1)
    d.arrow(66.6, 20.9, 73.4, 20.9)

    # 2: 열어 둔 포트로 들어간다
    d.arrow(30.2, 8.7, 73.4, 8.7)
    badge(d, 32.4, 8.7, 2)
    d.box(43.4, 6.7, 9.2, 4.0, P["bg"], ec=P["accent"], lw=1.6)
    d.ax.patches[-1].set_zorder(5)
    d.ax.text(48, 8.65, "3306", fontsize=10, color=P["text"], ha="center", va="center", zorder=6)
    d.text(40, 13.2, "-p로 연 포트", size=9.5, color=P["dim"])


diagram("02-container-port", draw, w=10, h=3.55, xmax=100, ymax=35.5)
