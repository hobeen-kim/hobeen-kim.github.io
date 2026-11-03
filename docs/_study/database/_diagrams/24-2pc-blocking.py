"""24장: 2PC 블로킹. 투표 뒤 코디네이터가 멈추면 참여자가 락을 쥔 채 기다린다."""
from matplotlib.patches import Rectangle

from _common import diagram

XC, X1, X2, XO = 14, 42, 68, 91   # 코디네이터, 참여자 1, 참여자 2, 다른 트랜잭션


def lifeline(d, x, y_top, y_bot, faint=False):
    d.ax.plot([x, x], [y_bot, y_top], color=d.P["edge"], lw=1.2,
              linestyle=(0, (4, 3)), zorder=1, alpha=0.35 if faint else 1.0)


def msg(d, x1, x2, y, label, reply=False, lx=None, color=None):
    P = d.P
    c = color or (P["orange"] if reply else P["accent"])
    d.arrow(x1, y, x2, y, color=c, ls="--" if reply else "-", lw=1.6)
    cx = lx if lx is not None else (x1 + x2) / 2
    d.text(cx, y + 1.3, label, size=9.5)


def draw(d):
    P = d.P
    heads = [(XC, "코디네이터", P["blue"]), (X1, "참여자 1\n(주문 DB)", P["green"]),
             (X2, "참여자 2\n(재고 DB)", P["green"]), (XO, "다른\n트랜잭션", P["gray"])]
    for x, label, fc in heads:
        d.box(x - 8, 44.5, 16, 6.5, fc)
        d.text(x, 47.75, label, size=10)
    lifeline(d, XC, 44.3, 31.5)
    lifeline(d, XC, 28.5, 2, faint=True)
    for x in (X1, X2, XO):
        lifeline(d, x, 44.3, 2)

    # 1단계
    msg(d, XC, X1 - 1, 41.0, "PREPARE", lx=28)
    msg(d, XC, X2 - 1, 38.6, "PREPARE", lx=55)
    msg(d, X1 - 1, XC, 35.6, "VOTE YES", reply=True, lx=28)
    msg(d, X2 - 1, XC, 33.2, "VOTE YES", reply=True, lx=55)

    # 코디네이터 장애
    cx, cy, r = XC, 30.0, 1.6
    d.ax.plot([cx - r, cx + r], [cy - r, cy + r], color=P["orange"], lw=3, zorder=5)
    d.ax.plot([cx - r, cx + r], [cy + r, cy - r], color=P["orange"], lw=3, zorder=5)
    d.text(XC, 26.0, "장애로 멈춤\n(2단계 메시지 없음)", size=9.5, color=P["orange"])

    # 결정을 기다리는 참여자(락 유지)
    for x, y_top in ((X1, 35.6), (X2, 33.2)):
        d.ax.add_patch(Rectangle((x - 0.9, 3), 1.8, y_top - 3,
                                 facecolor=P["brown"], edgecolor=P["edge"], lw=1.0, zorder=3))
    for x in (X1, X2):
        d.box(x - 9.5, 13.5, 8, 7.5, P["chip"])
        d.text(x - 5.5, 17.25, "커밋?\n롤백?", size=9.5)
    d.text(X1 + 1.6, 26.5, "결정을 기다리며\n락 유지", size=9, color=P["dim"], ha="left")
    d.text(X2 + 1.6, 26.5, "결정을 기다리며\n락 유지", size=9, color=P["dim"], ha="left")

    # 다른 트랜잭션이 같은 행을 고치려다 막힘
    msg(d, XO, X2 + 1, 10.0, "같은 행 UPDATE", lx=80, color=P["accent"])
    d.box(XO - 7, 2.5, 14, 4.8, P["gray"])
    d.text(XO, 4.9, "락 대기", size=9.5)


diagram("24-2pc-blocking", draw, w=12, h=6.3, ymax=52.5)
