"""1장 4절: 사용자 → 애플리케이션 서버(업무 로직 + DB 드라이버) → DB 서버(DBMS + 데이터 파일), 개발자 도구도 DB의 클라이언트."""
from matplotlib.patches import Ellipse, FancyBboxPatch, Rectangle

from _common import diagram


def cylinder(d, x, y, w, h, fc, ec):
    ax = d.ax
    eh = h * 0.16
    ax.add_patch(Ellipse((x + w / 2, y + eh / 2), w, eh, facecolor=fc, edgecolor=ec, lw=1.4, zorder=0.4))
    ax.add_patch(Rectangle((x, y + eh / 2), w, h - eh, facecolor=fc, edgecolor="none", zorder=0.5))
    ax.plot([x, x], [y + eh / 2, y + h - eh / 2], color=ec, lw=1.4, zorder=0.6)
    ax.plot([x + w, x + w], [y + eh / 2, y + h - eh / 2], color=ec, lw=1.4, zorder=0.6)
    ax.add_patch(Ellipse((x + w / 2, y + h - eh / 2), w, eh, facecolor=fc, edgecolor=ec, lw=1.4, zorder=0.7))


def group(d, x, y, w, h, fc, ec, ls="-"):
    d.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.6",
                                  facecolor=fc, edgecolor=ec, lw=1.2, linestyle=ls, zorder=0.1))


def draw(d):
    P = d.P
    # 사용자
    d.text(9, 41, "사용자", size=10.5, weight="bold")
    d.box(1, 29, 16, 7, P["blue"])
    d.text(9, 32.5, "웹 브라우저", size=9.5)
    d.box(1, 19, 16, 7, P["blue"])
    d.text(9, 22.5, "모바일 앱", size=9.5)
    d.arrow(17, 32.5, 26, 29.5)
    d.arrow(17, 22.5, 26, 25.5)
    d.text(19.6, 27.5, "HTTP", size=8.5, color=P["dim"])

    # DB의 클라이언트 묶음 (점선)
    group(d, 22.5, 2.2, 36.5, 41.6, "none", P["dim"], ls="--")
    d.text(24, 41.8, "DB 입장에서는 둘 다 클라이언트", size=8.5, color=P["dim"], ha="left")

    # 애플리케이션 서버
    group(d, 24.5, 16, 33, 22.5, P["gray"], P["edge"])
    d.text(26, 36, "애플리케이션 서버", size=10, weight="bold", ha="left")
    d.box(26, 21.5, 14, 11, P["green"])
    d.text(33, 27, "업무 로직\n(Spring Boot 등)", size=9)
    d.box(42, 21.5, 14, 11, P["purple"])
    d.text(49, 27, "DB 드라이버\n(JDBC 등)", size=9)
    d.arrow(40, 27, 42, 27, lw=1.4)

    # 개발자 도구
    d.box(26, 4.5, 30, 7, P["brown"])
    d.text(41, 8, "개발자 도구 (mysql, psql, DBeaver)", size=9)

    # DB 서버
    group(d, 66, 2.2, 33, 36.3, P["gray"], P["edge"])
    d.text(67.5, 36, "DB 서버", size=10, weight="bold", ha="left")
    d.text(97.5, 36, "MySQL 3306 / PostgreSQL 5432", size=7.8, color=P["dim"], ha="right")
    d.box(68.5, 6, 13.5, 26, P["purple"], ec=P["violet"], lw=1.6)
    d.text(75.25, 19, "DBMS\n프로그램\n\n(mysqld,\npostgres)", size=9)
    cylinder(d, 85, 10, 12.5, 18, P["green"], P["edge"])
    d.text(91.25, 17.5, "데이터\n파일\n(디스크)", size=9)
    d.arrow(82, 19, 85, 19, lw=1.4)

    # 클라이언트 → DB 서버
    d.arrow(56, 29.5, 68.5, 29.5)
    d.text(62.25, 31.0, "SQL", size=8.5, color=P["dim"])
    d.arrow(68.5, 24.5, 56, 24.5, color=P["orange"])
    d.text(62.25, 22.8, "결과 행", size=8.5, color=P["dim"])
    d.arrow(56, 8, 68.5, 10, lw=1.5)
    d.text(62.25, 6.6, "SQL", size=8.5, color=P["dim"])


diagram("01-client-server", draw, w=13, h=6, xmax=100, ymax=46)
