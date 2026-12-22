"""로그인만 묻는 API와, 이 자료를 봐도 되는지까지 묻는 API (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def row(y, title, second):
        d.text(1.5, y + 11.2, title, size=11.5, weight="bold", ha="left")
        d.box(1.5, y, 17, 7.4, P["gray"])
        d.text(10, y + 3.7, "준호의 요청\n민지의 101번 기록", size=10.2)
        d.box(28, y, 18, 7.4, P["purple"])
        d.text(37, y + 3.7, "누구인가?\n준호가 맞다", size=10.2)
        d.arrow(18.8, y + 3.7, 27.6, y + 3.7, color=P["orange"])
        if second:
            d.box(56, y, 19, 7.4, P["bg"], ec=P["accent"], lw=2.0)
            d.text(65.5, y + 3.7, "이 기록을 봐도 되나?\n준호는 볼 수 없다", size=10.2)
            d.arrow(46.3, y + 3.7, 55.6, y + 3.7, color=P["orange"])
            d.ax.plot([79.4, 79.4], [y - 0.4, y + 7.8], color=P["accent"], lw=3.2)
            d.arrow(75.3, y + 3.7, 79.0, y + 3.7, color=P["orange"], style="-")
        else:
            d.arrow(46.3, y + 3.7, 83.6, y + 3.7, color=P["orange"])
            d.text(65, y + 5.5, "더 묻지 않는다", size=10, color=P["dim"])
        d.box(84, y, 14.5, 7.4, P["green"])
        d.text(91.2, y + 3.7, "민지의\n101번 기록", size=10.2)

    row(17.6, "로그인만 물을 때", False)
    row(1.0, "하나를 더 물을 때", True)


diagram("09-two-questions", draw, w=10.4, h=3.2, ymax=31)
