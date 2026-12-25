"""22장 4절: 맑은 겨울날 딸기 온실의 시간표. 커튼, 난방기, 창을 언제 움직이나."""
from _common import diagram, plt

X0, X1 = 15.5, 97.0                           # 0시와 24시의 자리


def at(hour):
    return X0 + (X1 - X0) * hour / 24


def draw(d):
    P, ax = d.P, d.ax

    def bar(y, a, b, color, label="", size=10.5, h=5.2):
        ax.add_patch(plt.Rectangle((at(a), y - h / 2), at(b) - at(a), h, facecolor=P[color], edgecolor=P["edge"], lw=1.2, zorder=3))
        if label:
            d.text((at(a) + at(b)) / 2, y, label, size=size)

    ax.add_patch(plt.Rectangle((at(7.5), 5.4), at(17.5) - at(7.5), 33.4, facecolor=P["chip"], edgecolor="none", zorder=0))
    d.text(at(12.5), 36.6, "해가 떠 있는 동안", size=10, color=P["dim"])
    for name, y in (("보온커튼", 31.0), ("난방기", 23.0), ("창", 15.0)):
        d.text(X0 - 1.6, y, name, size=12, ha="right", weight="bold")
        ax.plot([X0, X1], [y, y], color=P["edge"], lw=0.9, ls=":", zorder=1)
    bar(31.0, 0, 8, "purple", "친다")
    bar(31.0, 17, 24, "purple", "친다")
    bar(23.0, 0, 8, "brown", "8 °C를 지킨다")
    bar(23.0, 18, 24, "brown", "8 °C를 지킨다")
    bar(15.0, 6, 7, "blue", h=2.6)
    bar(15.0, 9.5, 11.5, "blue", "조금", h=2.6)
    bar(15.0, 11.5, 15.0, "blue", "넓게")
    bar(15.0, 16.0, 17.0, "blue", h=2.6)
    for hour, label in ((6.5, "습기 빼기"), (10.5, "이산화탄소"), (13.25, "식히기"), (16.5, "습기 빼기")):
        d.text(at(hour), 9.6, label, size=10, color=P["accent"])
    for hour in range(0, 25, 3):
        ax.plot([at(hour)] * 2, [5.0, 5.9], color=P["edge"], lw=1.2)
        d.text(at(hour), 2.9, f"{hour}시", size=10, color=P["dim"])
    ax.plot([X0, X1], [5.4, 5.4], color=P["edge"], lw=1.2, zorder=2)


diagram("22-winter-day", draw, w=11.4, h=4.5, ymax=39.5)
