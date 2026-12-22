"""한 겹으로 지킬 때와 여러 겹으로 지킬 때 잃는 것의 차이 (light/dark PNG)."""
from _common import diagram

SIZE = 11


def draw(d):
    P = d.P
    h = 7.4

    def attacker(y):
        d.box(1.5, y, 9.6, h, P["brown"])
        d.text(6.3, y + h / 2, "공격자", size=SIZE)

    def layer(x, y, label):
        d.box(x, y, 13, h, P["bg"], ec=P["accent"], lw=1.8)
        d.text(x + 6.5, y + h / 2, label, size=SIZE)

    def lost(x, y, w, height, label):
        d.box(x, y, w, height, P["green"], ec=P["orange"], lw=2.2)
        d.text(x + w / 2, y + height / 2, label, size=SIZE)

    def step(x1, x2, y, lw=2.8):
        d.arrow(x1, y + h / 2, x2, y + h / 2, color=P["orange"], lw=lw)

    # 한 겹
    d.text(1.5, 37.4, "비밀번호 하나로 지킬 때", size=SIZE + 1, weight="bold", ha="left")
    y = 25.2
    attacker(y)
    step(11.4, 14.4, y)
    layer(14.8, y, "비밀번호")
    step(28.1, 69.6, y)
    lost(70, y - 3.4, 28.4, 14.2, "모든 농장의 기록")

    d.ax.plot([1.5, 98.4], [18.6, 18.6], color=P["edge"], lw=1, ls=(0, (4, 4)))

    # 여러 겹
    d.text(1.5, 14.8, "여러 겹으로 지킬 때", size=SIZE + 1, weight="bold", ha="left")
    y = 3
    attacker(y)
    step(11.4, 14.4, y)
    labels = ("비밀번호", "휴대폰으로\n한 번 더 확인", "맡은 농장만\n열리는 계정", "많이 열면\n울리는 알림")
    for i, label in enumerate(labels):
        x = 14.8 + i * 16.7
        layer(x, y, label)
        step(x + 13.3, x + 16.3, y, (2.8, 1.9, 1.3, 0.9)[i])   # 겹을 지날수록 가늘어진다
    lost(81.6, y + 0.6, 16.8, h - 1.2, "농장 몇 곳의 기록")


diagram("01-layers", draw, w=11, h=4.4, ymax=40)
