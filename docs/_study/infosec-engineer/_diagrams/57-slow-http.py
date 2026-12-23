"""CH57 3절 느린 공격 셋이 요청과 응답의 어디를 늦추는지: 가로가 시간이다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 45
X0 = 20.0
H = 6.0


def draw(d):
    P, ax = d.P, d.ax

    def cell(x, y, w, label, color="blue", hot=False):
        d.box(x, y, w, H, P[color], ec=P["orange"] if hot else None, lw=2.0 if hot else 1.2)
        d.text(x + w / 2, y + H / 2, label, size=SIZE)
        return x + w

    def wait(x, y, w):
        """아무것도 오지 않는 동안."""
        ax.plot([x + 0.6, x + w - 0.6], [y + H / 2] * 2, color=P["orange"], lw=2.0, ls=(0, (1.2, 2.2)), zorder=3)
        return x + w

    def row(y, name, sub):
        d.text(1, y + H / 2 + 1.5, name, size=SIZE + 1, ha="left")
        d.text(1, y + H / 2 - 1.7, sub, size=SIZE - 1, color=P["dim"], ha="left")

    y = 35.6
    row(y, "보통 요청", "곧바로 끝난다")
    x = cell(X0, y, 11, "머리글")
    x = cell(x + 0.6, y, 9, "빈 줄")
    x = cell(x + 0.6, y, 9, "본문")
    cell(x + 0.6, y, 11, "응답", "green")

    y = 24.6
    row(y, "Slowloris", "머리글을 늦춘다")
    x = X0
    for n in range(4):
        x = cell(x, y, 11, "한 줄", "brown", True)
        x = wait(x, y, 9)

    y = 13.6
    row(y, "RUDY", "본문을 늦춘다")
    x = cell(X0, y, 11, "머리글")
    x = cell(x + 0.6, y, 9, "빈 줄")
    x = wait(x, y, 6)
    for n in range(4):
        x = cell(x, y, 8, "1바이트", "brown", True)
        x = wait(x, y, 5.4)

    y = 2.6
    row(y, "Slow Read", "응답 받기를 늦춘다")
    x = cell(X0, y, 11, "머리글")
    x = cell(x + 0.6, y, 9, "빈 줄")
    x = wait(x, y, 6)
    for n in range(4):
        x = cell(x, y, 8, "응답 조금", "brown", True)
        x = wait(x, y, 5.4)

    d.text(X0 + 0.2, 43.6, "시간", size=SIZE - 0.5, color=P["dim"], ha="left")
    d.arrow(X0 + 5.6, 43.6, 99, 43.6, color=P["dim"], lw=1.1)


diagram("57-slow-http", draw, w=11, h=4.9, ymax=YMAX)
