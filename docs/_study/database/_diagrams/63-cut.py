"""63장 1절: 두 서버를 잇는 선이 끊겼을 때 전주 서버가 주문을 받는 경우와 거절하는 경우 (light/dark PNG)."""
from _common import badge, diagram


def scene(d, x, title, stock, answer, wrong, total):
    """한 장면. x는 왼쪽 끝이다."""
    P = d.P
    d.text(x + 25, 38.2, title, size=12, weight="bold")
    d.box(x + 1, 25, 19, 9, P["purple"])
    d.text(x + 10.5, 29.5, "서울 서버\n딸기 모종 10판", size=10.5)
    d.box(x + 30, 25, 19, 9, P["purple"])
    d.text(x + 39.5, 29.5, f"전주 서버\n딸기 모종 {stock}", size=10.5)

    # 끊긴 선
    for a, b in ((20.8, 23.4), (26.6, 29.2)):
        d.ax.plot([x + a, x + b], [29.5, 29.5], color=P["orange"], lw=2.2, ls=(0, (3, 2)), zorder=4)
    d.text(x + 25, 29.4, "x", size=14, color=P["orange"], weight="bold")
    d.text(x + 25, 32.4, "끊긴 선", size=9, color=P["dim"])

    for cx, name in ((10.5, "초록영농조합"), (39.5, "민지네 농장")):
        d.box(x + cx - 8, 6, 16, 5.4, P["gray"])
        d.text(x + cx, 8.7, name, size=10.5)
        d.arrow(x + cx - 4, 11.8, x + cx - 4, 24.4)
    d.text(x + 5.6, 18, "30판", size=10, ha="right")
    d.text(x + 34.6, 18, "30판", size=10, ha="right")
    d.arrow(x + 14.5, 24.4, x + 14.5, 11.8, ls="--")
    d.text(x + 15.4, 18, "됐다", size=10, ha="left")
    d.arrow(x + 43.5, 24.4, x + 43.5, 11.8, ls="--", color=P["orange"] if wrong else P["edge"])
    d.text(x + 44.4, 18, answer, size=10, ha="left")
    badge(d, x + 6.5, 13.4, 1)
    badge(d, x + 35.5, 13.4, 2)
    d.text(x + 25, 2.4, total, size=10.5, color=P["dim"])


def draw(d):
    scene(d, 0, "받는다", "10판", "됐다", True, "40판에서 60판을 팔았다")
    d.ax.plot([55.5, 55.5], [1, 39.6], color=d.P["edge"], lw=1.0, ls=":", zorder=1)
    scene(d, 58, "거절한다", "40판", "지금은\n안 된다", False, "40판에서 30판을 팔았다")


diagram("63-cut", draw, w=11.2, h=4.08, xmax=112, ymax=40.8)
