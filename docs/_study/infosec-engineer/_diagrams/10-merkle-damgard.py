"""CH10 4절 머클-담고르 구조와 길이 확장 공격: 해시값에서 계산을 이어 간다 (light/dark PNG)."""
from _common import diagram

W, YMAX = 13, 22.6
CHAIN, INPUT = 5.9, 16.9
BH = 6.2


def draw(d):
    P, ax = d.P, d.ax

    def node(x, y, w, label, color, ec=None, lw=1.4):
        d.box(x - w / 2, y - BH / 2, w, BH, P[color], ec=P[ec] if ec else None, lw=lw)
        d.text(x, y, label, size=11)

    def chain(x1, x2, color="accent"):
        d.arrow(x1, CHAIN, x2, CHAIN, color=P[color], lw=2)

    node(6.5, CHAIN, 10, "초깃값", "gray")
    for x, label in ((23, "블록 1"), (41, "블록 2\n(끝에 패딩)")):
        node(x, INPUT, 13, label, "green")
        node(x, CHAIN, 11, "압축 함수", "purple")
        d.arrow(x, INPUT - BH / 2 - 0.2, x, CHAIN + BH / 2 + 0.2, color=P["edge"])
    node(58.5, CHAIN, 11, "해시값", "blue", ec="accent", lw=2.6)
    chain(11.6, 17.3)
    chain(28.7, 35.3)
    chain(46.7, 52.8)

    ax.plot([67, 67], [1, 21.6], color=P["edge"], lw=1.1, ls=(0, (4, 4)), zorder=1)
    node(77, INPUT, 13, "덧붙인 글\n(끝에 패딩)", "brown", ec="orange", lw=2)
    node(77, CHAIN, 11, "압축 함수", "purple")
    node(93, CHAIN, 11.5, "덧붙인 글의\n해시값", "brown", ec="orange", lw=2)
    d.arrow(77, INPUT - BH / 2 - 0.2, 77, CHAIN + BH / 2 + 0.2, color=P["orange"], lw=2)
    chain(64.2, 71.3, "orange")
    chain(82.7, 87.0, "orange")


diagram("10-merkle-damgard", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
