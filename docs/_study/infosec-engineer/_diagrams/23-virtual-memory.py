"""CH23 3절 두 프로세스의 같은 가상 주소가 서로 다른 물리 메모리로 이어지는 모습 (light/dark PNG)."""
from _common import diagram

PAGES = ["스택", "힙", "데이터", "코드"]
H, W = 8.4, 22
LEFT_X, MID_X, RIGHT_X = 1, 38, 73


def draw(d):
    P = d.P

    def page(x, w, i, label, color, hot=False):
        y = 33.5 - i * H
        d.box(x, y, w, H - 1.2, P[color], ec=P["accent"] if hot else None, lw=2.2 if hot else 1.4)
        d.text(x + w / 2, y + (H - 1.2) / 2, label, size=11)
        return y + (H - 1.2) / 2

    def space(x):
        return [page(x, W, i, n + "\n0x420040" if n == "데이터" else n, "gray", n == "데이터")
                for i, n in enumerate(PAGES)]

    for x, label in ((LEFT_X, "프로세스 1동의 주소"), (MID_X - 1, "물리 메모리"), (RIGHT_X, "프로세스 2동의 주소")):
        d.text(x + W / 2, 45, label, size=12, color=P["dim"])
    left, right = space(LEFT_X), space(RIGHT_X)
    mid = [page(MID_X, 20, i, n, c, h) for i, (n, c, h) in enumerate([
        ("커널", "chip", False), ("temp = 24", "blue", True), ("코드", "blue", False), ("temp = 17", "blue", True)])]

    x1, x2 = LEFT_X + W + 0.4, RIGHT_X - 0.4
    m1, m2 = MID_X - 0.4, MID_X + 20.4
    d.arrow(x1, left[2], m1, mid[1])
    d.arrow(x2, right[2], m2, mid[3])
    d.arrow(x1, left[3], m1, mid[2] - 1.2, color=P["dim"], lw=1.3)
    d.arrow(x2, right[3], m2, mid[2] - 1.2, color=P["dim"], lw=1.3)

    d.box(MID_X, 0.6, 20, 5.4, P["green"])
    d.text(MID_X + 10, 3.3, "디스크(스왑)", size=11)
    d.path([(RIGHT_X + W + 0.4, right[1]), (98.6, right[1]), (98.6, 3.3), (m2, 3.3)],
           color=P["dim"], lw=1.3, ls="--")


diagram("23-virtual-memory", draw, w=11, h=5.2, ymax=48)
