"""백업이 모두 운영 계정에 있던 모습과, 한 벌을 백업 계정에 잠가 둔 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    bh = 6.6

    def attacker(y):
        d.box(1.5, y, 13.5, bh, P["brown"])
        d.text(8.25, y + bh / 2, "관리자가 된\n공격자", size=10.2)

    def account(x, y, w, name):
        d.box(x, y, w, 13.2, P["gray"])
        d.text(x + 1.6, y + 11.3, name, size=10.2, ha="left", weight="bold")

    def item(x, y, w, name, ec, color="green"):
        d.box(x, y, w, bh, P[color], ec=ec, lw=2)
        d.text(x + w / 2, y + bh / 2, name, size=10.2)

    # 위: 네 벌이 한 계정 안에 있다
    top = 23.6
    d.text(1.5, top + 15.6, "처음", size=11.6, weight="bold", ha="left")
    attacker(top + 2.2)
    d.arrow(15.6, top + 2.2 + bh / 2, 23.2, top + 2.2 + bh / 2, color=P["orange"], lw=2)
    d.text(19.3, top + 2.2 + bh / 2 + 2.2, "모두 지운다", size=9.4)
    account(24, top, 74.5, "운영 계정")
    for i, name in enumerate(("운영 DB\n밭 사진", "예비 DB", "자동 백업", "스냅샷")):
        item(26 + i * 18.1, top + 2.2, 16.2, name, P["orange"])

    ax.plot([1.5, 98.5], [20.6, 20.6], color=P["edge"], lw=1, ls=(0, (4, 4)))

    # 아래: 한 벌은 다른 계정의 잠긴 보관함에 있다
    bot = 1.0
    y = bot + 2.2
    d.text(1.5, bot + 15.6, "나중", size=11.6, weight="bold", ha="left")
    attacker(y)
    d.arrow(15.6, y + bh / 2, 23.2, y + bh / 2, color=P["orange"], lw=2)
    account(24, bot, 36.5, "운영 계정")
    for i, name in enumerate(("운영 DB\n밭 사진", "가까운\n사본")):
        item(26 + i * 16.8, y, 15.4, name, P["orange"])
    account(79, bot, 19.5, "백업 계정")
    item(81, y, 15.5, "잠긴 사본\n(35일)", P["accent"])
    d.arrow(61.2, y + 5.4, 78.2, y + 5.4, lw=2)
    d.text(69.7, y + 7.5, "넣기만 된다", size=9.6)
    d.arrow(61.2, y + 1.5, 73.4, y + 1.5, color=P["orange"], lw=2)
    ax.plot([74.5, 74.5], [y - 0.7, y + 3.7], color=P["accent"], lw=3.6, solid_capstyle="round", zorder=6)
    d.text(67.2, y - 1.0, "지우기는 막힌다", size=9.6)


diagram("19-locked-copy", draw, w=10.6, h=4.4, ymax=41)
