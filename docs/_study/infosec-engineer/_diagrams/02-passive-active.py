"""CH02 1절 소극적 공격 둘과 적극적 공격 넷: 공격자에게서 나가는 화살표가 있는가 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 71
M, X, S = 33, 62, 91          # 민지, 공격자, 주문 사이트의 세로줄
TOP = 63.6                    # 머리 상자의 아래쪽


def draw(d):
    P, ax = d.P, d.ax
    for x, name, color, w in ((M, "민지", "gray", 14), (X, "공격자", "brown", 14), (S, "주문 사이트", "blue", 16)):
        d.box(x - w / 2, TOP, w, 5.8, P[color])
        d.text(x, TOP + 2.9, name, size=SIZE + 0.5, weight="bold")
        ax.plot([x, x], [1.2, TOP], color=P["edge"], lw=1, ls=(0, (4, 4)), zorder=1)

    def label(x, y, s, color="text", size=SIZE - 0.5):
        ax.text(x, y, s, fontsize=size, color=P[color], ha="center", va="center", zorder=6,
                bbox=dict(boxstyle="square,pad=0.15", fc=P["bg"], ec="none"))

    def name(y, s):
        d.text(1.5, y, s, size=SIZE, ha="left", weight="bold")

    def look(y, s):
        """지나가는 것을 공격자가 보기만 한다."""
        ax.plot([X], [y], marker="o", ms=9, mfc=P["bg"], mec=P["orange"], mew=2.2, zorder=7)
        ax.plot([X, X], [y - 0.8, y - 2.4], color=P["orange"], lw=1.6, ls=":", zorder=3)
        label(X, y - 3.7, s, "orange")

    # 소극적 공격
    d.text(1.5, 61.0, "소극적 공격", size=SIZE + 1, color=P["accent"], ha="left", weight="bold")
    name(55.6, "도청")
    d.arrow(M, 55.6, S, 55.6)
    label(47, 57.4, "모종 100판")
    look(55.6, "내용을 읽는다")
    name(46.6, "트래픽 분석")
    d.arrow(M, 46.6, S, 46.6)
    label(47, 48.4, "암호화한 주문")
    look(46.6, "언제 얼마나 오가는지 센다")

    ax.plot([1, 99], [40.0, 40.0], color=P["edge"], lw=1.2, zorder=1)

    # 적극적 공격
    d.text(1.5, 37.4, "적극적 공격", size=SIZE + 1, color=P["accent"], ha="left", weight="bold")
    name(31.6, "변조")
    d.arrow(M, 31.6, X, 31.6)
    label(47, 33.4, "모종 100판")
    d.arrow(X, 31.6, S, 31.6, color=P["orange"])
    label(77, 33.4, "모종 1,000판")

    name(23.2, "재전송")
    d.arrow(M, 24.6, S, 24.6)
    label(47, 26.4, "모종 100판")
    d.arrow(X, 21.0, S, 21.0, color=P["orange"])
    label(77, 22.7, "베껴 둔 것을 그대로 다시")

    name(14.0, "신분 위장")
    d.arrow(X, 14.0, S, 14.0, color=P["orange"])
    label(77, 15.8, "\"나는 민지다\"")

    name(5.4, "서비스 거부")
    for dy in (1.5, 0, -1.5):
        d.arrow(X, 4.4 + dy, S, 4.4 + dy, color=P["orange"], lw=1.5)
    label(77, 8.0, "요청을 쏟아붓는다")
    d.arrow(M, 4.4, 54, 4.4)
    label(44, 6.2, "들어가지 못한다")
    ax.plot([55.4, 55.4], [2.6, 6.2], color=P["orange"], lw=3.4, solid_capstyle="round", zorder=5)


diagram("02-passive-active", draw, w=9.6, h=YMAX * 0.103, ymax=YMAX)
