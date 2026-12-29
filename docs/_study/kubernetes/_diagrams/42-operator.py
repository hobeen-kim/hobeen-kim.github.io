"""42장 2절: 오퍼레이터가 Cluster 하나를 보고 파드 셋과 디스크 셋과 서비스를 만들고 지켜본다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 41, 22, 10, P["brown"])
    d.text(13, 46, "Cluster farm-pg\n(인스턴스 셋)", size=10)
    d.box(39, 41, 26, 10, P["purple"], ec=P["accent"], lw=2)
    d.text(52, 46, "CloudNativePG\n오퍼레이터", size=10)
    d.arrow(24.6, 46, 38.4, 46, ls="--")
    d.text(31.5, 48.3, "지켜본다", size=9.2, color=P["dim"])

    xs = (32, 58, 84)
    for i, x in enumerate(xs):
        main = i == 0
        d.box(x - 10, 20, 20, 10, P["blue"], ec=P["accent"] if main else None, lw=2.4 if main else 1.4)
        d.text(x, 25, f"farm-pg-{i + 1}\n({'프라이머리' if main else '레플리카'})", size=9.8)
        d.box(x - 7.5, 11, 15, 7.6, P["brown"])
        d.text(x, 14.8, "디스크", size=9.6)
    d.path([(52, 40.6), (52, 35), (32, 35), (32, 30.4)], ls="--")
    d.path([(52, 40.6), (52, 35), (58, 35), (58, 30.4)], ls="--")
    d.path([(52, 40.6), (52, 35), (84, 35), (84, 30.4)], ls="--")
    d.text(76, 37, "만들고, 살피고, 승격한다", size=9.2, color=P["dim"])
    d.arrow(42.4, 25, 47.6, 25, color=P["violet"])
    d.path([(40.8, 19.6), (40.8, 7.5), (75.2, 7.5), (75.2, 19.6)], color=P["violet"])
    d.text(58, 5, "변경을 보낸다", size=9.2, color=P["dim"])

    d.box(1, 20, 14, 10, P["green"])
    d.text(8, 25, "서비스\nfarm-pg-rw", size=9.6)
    d.arrow(15.4, 25, 21.6, 25)


diagram("42-operator", draw, w=11, h=5, ymax=53)
