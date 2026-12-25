"""23장 3절: 온도 눈금 위에 차례로 세운 장치. 난방과 환기 사이를 비워 둔다."""
from _common import diagram, plt

T0, T1 = 4.0, 33.0                            # 그림에 담은 온도의 범위
X0, X1 = 14.0, 97.0


def at(t):
    return X0 + (X1 - X0) * (t - T0) / (T1 - T0)


def draw(d):
    P, ax = d.P, d.ax
    ax.add_patch(plt.Rectangle((at(8), 7.0), at(25) - at(8), 36.0, facecolor=P["chip"], edgecolor=P["edge"], lw=1.0, ls=":", zorder=0))
    d.text((at(8) + at(25)) / 2, 27.4, "아무것도 돌리지 않는 구간", size=12.5, weight="bold")
    d.text((at(8) + at(25)) / 2, 23.0, "볕이 데운 열을 모은다", size=11, color=P["dim"])
    rows = [("난방기", 38.0, T0, 8, "brown", "8 °C 아래"), ("옆창", 29.6, 25, T1, "blue", "25 °C부터"),
            ("천창", 21.2, 27, T1, "blue", "27 °C부터"), ("배기팬", 12.8, 29, T1, "blue", "29 °C부터")]
    for name, y, a, b, color, label in rows:
        d.text(X0 - 1.6, y, name, size=12, ha="right", weight="bold")
        ax.plot([X0, X1], [y, y], color=P["edge"], lw=0.9, ls=":", zorder=1)
        ax.add_patch(plt.Rectangle((at(a), y - 2.9), at(b) - at(a), 5.8, facecolor=P[color], edgecolor=P["edge"], lw=1.3, zorder=3))
        d.text((at(a) + at(b)) / 2, y, label, size=10.5)
    ax.plot([X0, X1], [7.0, 7.0], color=P["edge"], lw=1.3, zorder=2)
    for t in (8, 15, 20, 25, 27, 29):
        ax.plot([at(t)] * 2, [6.4, 7.6], color=P["edge"], lw=1.3)
        d.text(at(t), 4.4, f"{t}", size=10.5, color=P["dim"])
    d.text((X0 + X1) / 2, 1.5, "온실 온도(°C)", size=11, color=P["dim"])


diagram("23-stages", draw, w=11, h=4.6, ymax=44)
