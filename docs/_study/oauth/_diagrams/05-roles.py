"""CH05 1절 네 역할의 관계 (light/dark PNG)."""
from _common import diagram


def dotted(d, x1, y1, x2, y2, color, ls):
    """점선 화살표. 촉은 실선으로 따로 그려야 깨져 보이지 않는다."""
    n = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
    ux, uy = (x2 - x1) / n, (y2 - y1) / n
    d.ax.plot([x1, x2 - ux * 1.6], [y1, y2 - uy * 1.6], color=color, lw=1.8, ls=ls, zorder=4)
    d.arrow(x2 - ux * 1.6, y2 - uy * 1.6, x2, y2, color=color)


def draw(d):
    P = d.P
    d.box(60, 2.5, 38.5, 47, P["chip"])
    d.text(79, 46.4, "새싹농장", size=11, color=P["dim"])

    d.box(2, 33, 23, 10, P["gray"])
    d.text(13.5, 38, "민지\n(자원 소유자)", size=11)
    d.box(2, 6.5, 23, 10, P["blue"])
    d.text(13.5, 11.5, "수확일지\n(클라이언트)", size=11)
    d.box(66, 33, 26, 10, P["purple"])
    d.text(79, 38, "인가 서버", size=11)
    d.box(66, 6.5, 26, 10, P["green"])
    d.text(79, 11.5, "새싹농장 API\n(자원 서버)", size=11)

    d.arrow(25.6, 39.5, 65.4, 39.5)
    d.text(42.5, 41.6, "비밀번호로 로그인하고 허락한다", size=9.8)
    d.arrow(65.4, 34.2, 25.6, 15.2)
    d.text(47.6, 28.6, "액세스 토큰을 내준다", size=9.8, ha="right")
    d.arrow(25.6, 12.2, 65.4, 12.2)
    d.text(44, 14.2, "토큰을 내민다", size=9.8)
    dotted(d, 65.4, 8.4, 25.6, 8.4, P["accent"], (0, (4, 2)))
    d.text(43, 6.2, "작업 기록을 내준다", size=9.8)

    d.arrow(13.5, 32.4, 13.5, 17.2)
    d.text(12.2, 24.8, "일지를\n본다", size=9.8, ha="right")
    dotted(d, 82, 17.2, 82, 32.4, P["dim"], (0, (1.5, 1.5)))
    d.text(80.6, 24.8, "이 서버가 낸\n토큰만 믿는다", size=9.8, ha="right")


diagram("05-roles", draw, w=10, h=5.2, ymax=52)
