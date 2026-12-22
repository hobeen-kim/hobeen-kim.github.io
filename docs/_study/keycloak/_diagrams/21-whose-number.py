"""CH21 1절 같은 2042를 넣어도 무엇과 견주느냐에 따라 갈리는 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def lane(y, question, data, outcome, color):
        d.box(29, y - 5, 21, 10, P["purple"])
        d.text(39.5, y, question, size=10.8)
        d.box(56.5, y - 5, 19, 10, P["chip"])
        d.text(66, y, data, size=10.2)
        d.box(83.5, y - 5, 15, 10, P["bg"], ec=P[color], lw=2.0)
        d.text(91, y, outcome, size=10.8)
        d.arrow(50.8, y, 55.9, y, color=P["edge"])
        d.arrow(76.3, y, 82.9, y, color=P[color], lw=2.2)

    d.box(1.5, 13, 20, 13, P["gray"])
    d.text(11.5, 19.5, "worker02로 로그인한\n자리에 준호가 자기\n사번 2042를 넣었다", size=10.5)
    d.arrow(22.3, 22, 28.3, 30, color=P["edge"])
    d.arrow(22.3, 17, 28.3, 9, color=P["edge"])
    lane(31, "어딘가에 있는\n번호인가?", "2042  준호\n2043  worker02", "있다\n들여보낸다", "orange")
    lane(8, "이 계정의\n번호인가?", "worker02의 사번\n2043", "다르다\n다시 묻는다", "accent")


diagram("21-whose-number", draw, w=10.5, h=4.1, ymax=39)
