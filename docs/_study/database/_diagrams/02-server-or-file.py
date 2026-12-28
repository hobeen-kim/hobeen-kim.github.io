"""2장 6절: 여러 앱이 서버 하나에 말을 거는 MySQL과, 앱 속에 들어가 파일 하나를 여는 SQLite (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.text(26, 27.6, "MySQL: 서버에 말을 건다", size=11.5)
    d.text(80, 27.6, "SQLite: 앱이 파일을 연다", size=11.5)
    d.ax.plot([57.5, 57.5], [1.5, 28.6], color=P["edge"], lw=1.1, ls=(0, (4, 4)))

    # 왼쪽: 여러 앱, 서버 하나
    for i, name in enumerate(("앱 서버", "송장 프로그램", "소라의 대화창")):
        y = 18.4 - 7.4 * i
        d.box(1, y, 16, 5.2, P["gray"])
        d.text(9, y + 2.6, name, size=10)
        d.arrow(17.5, y + 2.6, 28.4, 13.6 + (1 - i) * 3.2, lw=1.5)
    d.box(29, 7.4, 12, 12.4, P["purple"])
    d.text(35, 13.6, "MySQL\n서버", size=10.5)
    d.box(47, 9.6, 8, 8, P["blue"])
    d.text(51, 13.6, "데이터\n파일", size=9.5)
    d.arrow(41.6, 13.6, 46.4, 13.6, lw=1.5)

    # 오른쪽: 앱 하나, 파일 하나
    d.box(61, 3.6, 22, 20.2, P["gray"])
    d.text(72, 20.6, "배송 담당의 휴대폰 앱", size=10)
    d.box(64, 13.2, 16, 4.6, P["chip"])
    d.text(72, 15.5, "앱의 코드", size=9.5)
    d.box(64, 5.6, 16, 4.6, P["purple"])
    d.text(72, 7.9, "SQLite", size=10.5)
    d.arrow(72, 12.8, 72, 10.7, lw=1.5)
    d.box(90, 3.9, 9, 8, P["blue"])
    d.text(94.5, 7.9, "shop.db", size=9.5)
    d.arrow(80.6, 7.9, 89.4, 7.9, lw=1.5)


diagram("02-server-or-file", draw, w=10, h=3.0, xmax=100, ymax=30)
