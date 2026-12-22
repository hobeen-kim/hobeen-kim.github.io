"""CH3 2절 일과 돈을 나누는 모습 (light/dark PNG)."""
from _common import diagram, Line2D


def draw(d):
    P = d.P

    def node(x, y, w, h, label, color, step=None):
        d.box(x, y, w, h, P[color])
        d.text(x + w / 2, y + h / 2, label, size=11)
        if step:
            d.text(x + w / 2, y + h + 1.9, step, size=9.5, color=P["dim"])

    # 위 줄: 로그인이 건너가는 순서
    node(1.5, 23, 16, 8.5, "로그인을\n훔치는 사람", "brown")
    node(27, 23, 16, 8.5, "접근 중개인", "brown", "들어온다")
    node(53, 23, 17, 8.5, "가맹 공격자", "brown", "옮겨 다닌다, 이득을 얻는다")
    node(82, 23, 16.5, 8.5, "피해 회사", "blue")
    # 아래 줄
    node(53, 2, 17, 8, "랜섬웨어 운영자", "brown")
    node(82, 2, 16.5, 8, "협상가", "chip")

    # 공격에 쓰이는 것(주황)
    d.arrow(17.8, 27.2, 26.7, 27.2, color=P["orange"])
    d.text(22.2, 29.3, "로그인", size=9.5)
    d.arrow(43.3, 28.9, 52.7, 28.9, color=P["orange"])
    d.text(48, 31.0, "로그인", size=9.5)
    d.arrow(70.3, 28.9, 81.7, 28.9, color=P["orange"])
    d.text(76, 31.0, "빼내고 잠근다", size=9.5)
    d.arrow(57.5, 10.3, 57.5, 22.7, color=P["orange"])
    d.text(56.6, 14.6, "프로그램과\n협박용 사이트", size=9.5, ha="right")
    d.arrow(81.7, 7.8, 70.6, 22.6, color=P["orange"], ls="--")
    d.text(78.4, 14.6, "빼돌린 협상 전략", size=9.5, ha="left")

    # 돈(보라)
    d.arrow(81.7, 25.4, 70.3, 25.4, color=P["violet"])
    d.text(77.2, 23.2, "몸값", size=9.5, color=P["violet"])
    d.arrow(52.7, 25.4, 43.3, 25.4, color=P["violet"])
    d.text(48, 21.4, "한 번 값이나\n몸값의 일부", size=9.5, color=P["violet"])
    d.arrow(65.5, 22.7, 65.5, 10.3, color=P["violet"])
    d.text(64.6, 14.6, "20%", size=9.5, color=P["violet"], ha="right")

    d.legend([
        Line2D([0], [0], color=P["orange"], lw=2, label="공격에 쓰이는 것"),
        Line2D([0], [0], color=P["violet"], lw=2, label="돈"),
    ], loc="lower left", anchor=(0.005, 0.03), fontsize=9.5)


diagram("03-division", draw, w=12, h=4.2, ymax=35)
