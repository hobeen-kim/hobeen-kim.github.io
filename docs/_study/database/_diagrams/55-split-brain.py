"""55장 4절: 레플리카를 올렸는데 옛 프라이머리도 살아 있어, 두 서버가 같은 번호로 다른 주문을 받은 모습 (light/dark PNG)."""
from _common import diagram, table


def draw(d):
    P = d.P
    sides = ((2.0, "옛 프라이머리", "앱 서버 1", "민지네 농장"), (56.0, "새 프라이머리", "앱 서버 2, 3", "초록영농조합"))
    for x, name, app, who in sides:
        d.box(x + 11.0, 30.4, 20.0, 4.8, P["gray"])
        d.text(x + 21.0, 32.8, app, size=10.5)
        d.arrow(x + 21.0, 30.0, x + 21.0, 25.0)
        d.text(x + 23.0, 27.5, "주문", size=9.5, color=P["dim"], ha="left")
        d.box(x, 1.6, 42.0, 23.0, P["purple"])
        d.text(x + 2.0, 22.3, name, size=11, ha="left")
        table(d, x + 3.0, 17.4, "orders", ("id", "member"), [("20420", who)], (9.5, 13.5), marks={(0, 0): "brown"})
        table(d, x + 29.0, 17.4, "딸기 재고", ("stock",), [("10",)], (10.0,))
        d.text(x + 3.0, 5.6, "딸기 모종 30판을 팔았다", size=9.5, ha="left")
    y = 13.0
    d.ax.plot([44.6, 48.4], [y, y], color=P["orange"], lw=2.0, ls=(0, (3, 2)), zorder=4)
    d.ax.plot([51.6, 55.4], [y, y], color=P["orange"], lw=2.0, ls=(0, (3, 2)), zorder=4)
    d.text(50.0, y, "x", size=15, color=P["orange"])
    d.text(50.0, y + 3.4, "끊겼다", size=9.5, color=P["orange"])


diagram("55-split-brain", draw, w=10, h=3.65, xmax=100, ymax=36.5)
