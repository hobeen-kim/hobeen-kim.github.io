"""CH27 3절 콘텐츠 무해화: 뜯고, 빼고, 다시 조립한다 (light/dark PNG)."""
from _common import diagram

PARTS = [("글", True), ("그림과 표", True), ("매크로", False), ("다른 프로그램과의 연결", False), ("끼워 넣은 실행 파일", False)]


def draw(d):
    P = d.P
    d.ax.set_ylim(7.5, 48)
    for x, name in ((11, "받은 문서"), (49, "부품으로 뜯는다"), (88, "새로 만든 문서")):
        d.text(x, 45.2, name, size=11.5)
    d.box(2, 9, 18, 32, P["chip"])
    d.box(79, 27.4, 18, 13.6, P["chip"], ec=P["accent"], lw=2.2)
    y = 41
    for name, keep in PARTS:
        y -= 6.4
        d.box(3.5, y + 0.5, 15, 5.2, P["green" if keep else "brown"])
        d.text(11, y + 3.1, name.replace("과의 ", "과의\n").replace("넣은 ", "넣은\n"), size=9)
        d.box(36, y + 0.5, 26, 5.2, P["green" if keep else "brown"])
        d.text(49, y + 3.1, name, size=10.5)
        if keep:
            d.arrow(62.6, y + 3.1, 78.4, y + 3.1)
            d.box(80.5, y + 0.5, 15, 5.2, P["green"])
            d.text(88, y + 3.1, name, size=10)
        else:
            d.arrow(62.6, y + 3.1, 69.5, y + 3.1, color=P["orange"])
            d.text(71, y + 3.1, "버린다", size=10.5, ha="left")
    d.arrow(20.6, 25, 35.2, 25)


diagram("27-cdr", draw, w=10.5, h=4.3, ymax=48)
