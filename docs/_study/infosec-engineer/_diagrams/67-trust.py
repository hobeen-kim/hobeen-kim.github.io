"""CH67 5절 민지의 공개키를 믿는 두 방법: 아는 사람의 보증과 인증기관의 인증서 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def node(x, y, label, color, w=17, h=7, ec=None):
        d.box(x, y, w, h, P[color], ec=ec, lw=2.4 if ec else 1.4)
        d.text(x + w / 2, y + h / 2, label, size=11)

    def believes(x1, x2, y):
        # 몸통만 점선으로 그린다. 화살표째 점선이면 화살촉까지 끊겨 보인다
        d.ax.plot([x1, x2 - 1.6], [y, y], color=P["accent"], lw=1.8, ls="--", zorder=4)
        d.arrow(x2 - 1.7, y, x2, y)

    # 왼쪽: PGP
    d.text(24, 38.6, "PGP: 신뢰의 망", size=11.5, weight="bold")
    node(1, 4, "소라", "gray")
    node(15.5, 24, "준호", "gray", ec=P["accent"])
    node(30, 4, "민지의 공개키", "green")
    d.arrow(10.5, 11.4, 20, 23.6)
    d.text(6.4, 18.6, "직접 만나\n확인했다", size=10)
    d.arrow(28, 23.6, 37.5, 11.4)
    d.text(41.6, 18.6, "서명해\n보증한다", size=10)
    believes(18.6, 29.6, 7.5)
    d.text(24, 9.4, "믿는다", size=10)
    d.ax.plot([50, 50], [2, 39], color=P["edge"], lw=1.0, ls=":")
    # 오른쪽: S/MIME
    d.text(76, 38.6, "S/MIME: 인증기관", size=11.5, weight="bold")
    node(53, 4, "소라", "gray")
    node(67.5, 24, "인증기관(CA)", "purple", ec=P["accent"])
    node(82, 4, "민지의 인증서", "green")
    d.arrow(62.5, 11.4, 72, 23.6)
    d.text(57.4, 18.6, "루트를 미리\n믿어 둔다", size=10)
    d.arrow(80, 23.6, 89.5, 11.4)
    d.text(93, 18.6, "서명해\n발급한다", size=10)
    believes(70.6, 81.6, 7.5)
    d.text(76, 9.4, "믿는다", size=10)


diagram("67-trust", draw, w=11, h=4.6, ymax=41)
