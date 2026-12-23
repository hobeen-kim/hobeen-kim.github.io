"""CH84 5절 버릴 매체를 지우는 방법 고르기 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 38


def draw(d):
    P, ax = d.P, d.ax

    def node(x, y, w, h, color, s, **kw):
        d.box(x, y, w, h, P[color], **kw)
        d.text(x + w / 2, y + h / 2, s, size=SIZE)

    node(1, 15.4, 14.4, 7.2, "gray", "다시 쓸 것인가", ec=P["accent"], lw=2.0)
    node(26, 23.6, 14.4, 7.2, "gray", "어떤 매체인가", ec=P["accent"], lw=2.0)
    node(52, 29.4, 24, 6.6, "blue", "덮어쓴다")
    node(52, 18.4, 24, 6.6, "blue", "지움 명령을 쓰거나\n암호 열쇠를 없앤다")
    node(52, 2.0, 24, 6.6, "blue", "부수거나 태운다")
    node(86, 23.6, 13, 6.6, "green", "확인한다")
    node(86, 11.2, 13, 6.6, "green", "폐기 대장에\n적는다")

    # 갈래
    d.path([(8.2, 22.8), (8.2, 27.2), (25.8, 27.2)])
    d.text(16.4, 29.0, "예", size=SIZE, color=P["accent"], weight="bold")
    d.path([(8.2, 15.2), (8.2, 5.3), (51.8, 5.3)])
    d.text(16.4, 7.1, "아니요", size=SIZE, color=P["accent"], weight="bold")
    d.path([(33.2, 31.0), (33.2, 32.7), (51.8, 32.7)])
    d.text(43.0, 34.5, "HDD", size=SIZE, color=P["accent"], weight="bold")
    d.path([(33.2, 23.4), (33.2, 21.7), (51.8, 21.7)])
    d.text(43.0, 19.6, "SSD, USB", size=SIZE, color=P["accent"], weight="bold")

    # 모두 확인하고 적는다
    for y in (32.7, 21.7, 5.3):
        ax.plot([76.3, 81], [y, y], color=P["dim"], lw=1.6, zorder=3)
    ax.plot([81, 81], [5.3, 32.7], color=P["dim"], lw=1.6, zorder=3)
    d.arrow(81, 26.9, 85.9, 26.9, color=P["dim"], lw=1.6)
    d.arrow(92.5, 23.4, 92.5, 18.0, color=P["dim"], lw=1.6)


diagram("84-media-disposal", draw, w=9.6, h=YMAX * 0.108, ymax=YMAX)
