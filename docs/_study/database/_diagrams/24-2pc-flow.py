"""24장: 2PC 정상 흐름. 1단계 PREPARE와 투표, 2단계 COMMIT과 ACK."""
from matplotlib.patches import Rectangle

from _common import diagram

XC, X1, X2 = 24, 57, 88   # 코디네이터, 참여자 1, 참여자 2


def lifeline(d, x, y_top, y_bot):
    d.ax.plot([x, x], [y_bot, y_top], color=d.P["edge"], lw=1.2,
              linestyle=(0, (4, 3)), zorder=1)


def msg(d, x1, x2, y, label, reply=False, lx=None, sub=None):
    P = d.P
    d.arrow(x1, y, x2, y, color=P["orange"] if reply else P["accent"],
            ls="--" if reply else "-", lw=1.6)
    cx = lx if lx is not None else (x1 + x2) / 2
    d.text(cx, y + 1.3, label, size=9.5)
    if sub:
        d.text(cx, y - 1.4, sub, size=8.5, color=d.P["dim"])


def draw(d):
    P = d.P
    # 단계 띠
    d.ax.add_patch(Rectangle((1, 33.4), 98, 16.4, facecolor=P["gray"], edgecolor="none", zorder=0))
    d.ax.add_patch(Rectangle((1, 9.5), 98, 20.1, facecolor=P["gray"], edgecolor="none", zorder=0))
    d.text(2.5, 48.2, "1단계: Prepare(투표)", size=9.5, color=P["dim"], ha="left")
    d.text(2.5, 28.0, "2단계: Commit", size=9.5, color=P["dim"], ha="left")

    # 머리 상자와 생명선
    heads = [(XC, "코디네이터", P["blue"]), (X1, "참여자 1\n(주문 DB)", P["green"]),
             (X2, "참여자 2\n(재고 DB)", P["green"])]
    for x, label, fc in heads:
        d.box(x - 9, 51.5, 18, 6.5, fc)
        d.text(x, 54.75, label, size=10)
        lifeline(d, x, 51.3, 3)

    # 락을 쥔 구간(참여자)
    for x, y_top, y_bot in ((X1, 40.0, 17.8), (X2, 36.6, 13.8)):
        d.ax.add_patch(Rectangle((x - 0.9, y_bot), 1.8, y_top - y_bot,
                                 facecolor=P["brown"], edgecolor=P["edge"], lw=1.0, zorder=3))
    d.text(X1 + 1.8, 29.0, "락 유지", size=8.5, color=P["dim"], ha="left")
    d.text(X2 + 1.8, 26.0, "락 유지", size=8.5, color=P["dim"], ha="left")

    # 1단계
    msg(d, XC, X1 - 1, 46.5, "PREPARE", lx=40)
    msg(d, XC, X2 - 1, 44.0, "PREPARE", lx=73)
    msg(d, X1 - 1, XC, 40.0, "VOTE YES", reply=True, lx=40, sub="락 획득, 로그 기록")
    msg(d, X2 - 1, XC, 36.6, "VOTE YES", reply=True, lx=73, sub="락 획득, 로그 기록")

    # 결정 기록
    d.box(XC - 8.5, 30.2, 17, 2.6, P["chip"])
    d.text(XC, 31.5, "커밋 결정을 로그에 기록", size=8.5)

    # 2단계
    msg(d, XC, X1 - 1, 25.4, "COMMIT", lx=40)
    msg(d, XC, X2 - 1, 22.8, "COMMIT", lx=73)
    msg(d, X1 - 1, XC, 17.8, "ACK", reply=True, lx=40)
    msg(d, X2 - 1, XC, 13.8, "ACK", reply=True, lx=73)

    d.box(XC - 8.5, 4.8, 17, 3.6, P["blue"])
    d.text(XC, 6.6, "트랜잭션 완료", size=9.5)


diagram("24-2pc-flow", draw, w=12, h=7, ymax=58.33)
