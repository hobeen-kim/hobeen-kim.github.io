"""34장 1절: 공책 세 권에 저마다 다른 이름으로 적힌 줄이, 논 번호를 붙이면 한 줄로 이어지는 모습."""
from _common import diagram

ROWS = [("작업 일지", "\"서쪽 끝 논, 약 한 번 더\"", "1번, 약 5만 원"),
        ("자재 공책", "\"앞들 비료 211만 원\"", "1번, 비료 21만 원"),
        ("판 기록", "\"앞들 벼 전부 5,395만 원\"", "1번, 벼 498만 원")]


def draw(d):
    P = d.P
    d.text(17.5, 40.4, "공책에 적힌 말", size=12.5)
    d.text(57.5, 40.4, "논 번호를 붙이면", size=12.5)
    for i, (book, line, tagged) in enumerate(ROWS):
        y = 27.4 - i * 12.2
        d.box(1, y, 33, 9.4, P["gray"])
        d.text(3, y + 6.9, book, size=10.5, color=P["dim"], ha="left")
        d.text(17.5, y + 3.2, line, size=11.5)
        d.arrow(34.6, y + 4.7, 45.8, y + 4.7, ls="--")
        d.box(46.4, y + 0.9, 22.4, 7.6, P["blue"])
        d.text(57.6, y + 4.7, tagged, size=11.5)
        d.path([(69.4, y + 4.7), (74.2, y + 4.7), (74.2, 19.9), (79, 19.9)], head=i == 1)
    d.box(79.6, 13.4, 19, 13, P["purple"])
    d.text(89.1, 21.6, "1번 논 한 줄", size=11)
    d.text(89.1, 17.4, "남은 돈 242만 원", size=12)


diagram("34-three-notebooks", draw, w=10.5, h=4.5, ymax=43)
