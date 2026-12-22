"""CH24 5절 가운데 서버에서 한 번 잘못 이으면 뒤의 앱이 모두 남의 계정으로 열린다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 11.5, 25, 14, P["gray"])
    d.text(14.5, 21.6, "조합 서버의 계정", size=11)
    d.text(14.5, 16, "이메일 칸에\nsora@saessak.example", size=9.6)
    d.arrow(27.8, 18.5, 38.2, 18.5, color=P["orange"])
    d.box(39, 4.5, 25, 28, P["purple"])
    d.text(51.5, 27.5, "새싹농장 인가 서버", size=11.5)
    d.box(41.5, 9.5, 20, 13, P["chip"], ec=P["orange"])
    d.text(51.5, 18.9, "이메일이 같으니 잇는다", size=9.6, color=P["orange"])
    d.text(51.5, 13.6, "조합의 이 사람\n= 소라", size=10)
    for y, name in ((27.2, "새싹농장 웹"), (14.2, "밭 통계 사이트"), (1.2, "새싹농장 앱")):
        d.box(77, y, 21, 8.6, P["blue"])
        d.text(87.5, y + 5.7, name, size=10.8)
        d.text(87.5, y + 2.4, "소라로 열린다", size=9.3, color=P["orange"])
        d.arrow(64.8, 18.5 + (y - 14.2) * 0.3, 76.2, y + 4.3, color=P["orange"])


diagram("24-wrong-link", draw, w=10.5, h=4.0, ymax=37)
