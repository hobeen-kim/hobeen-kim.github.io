"""CH15 6절 임시 잠금과 영구 잠금에서 돌아오는 길 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax

    def label(x, y, s, color=None, ha="center", size=9.6):
        ax.text(x, y, s, fontsize=size, color=color or P["text"], ha=ha, va="center", zorder=6, linespacing=1.3,
                bbox=dict(boxstyle="square,pad=0.2", fc=P["bg"], ec="none"))

    d.box(2, 17, 20, 14, P["green"])
    d.text(12, 24, "로그인할 수 있다", size=11)
    d.box(72, 33, 26, 11, P["purple"])
    d.text(85, 38.5, "임시 잠금\n(Enabled는 켜져 있다)", size=10.6)
    d.box(72, 4, 26, 11, P["purple"], ec=P["orange"], lw=2.0)
    d.text(85, 9.5, "영구 잠금\n(Enabled가 꺼져 있다)", size=10.6)

    # 임시 잠금: 저절로 풀린다
    d.arrow(20, 31.6, 71.4, 42, color=P["edge"], lw=1.4)
    label(42, 41.4, "문턱만큼 틀린다", P["dim"])
    d.arrow(71.4, 35.6, 22.6, 27.2)
    label(50, 28.4, "시간이 지나거나 관리자가 푼다")

    # 영구 잠금: 사용자를 다시 켜야 풀린다
    d.arrow(22.6, 20.4, 71.4, 13.2, color=P["edge"], lw=1.4)
    label(50, 19.6, "문턱만큼 틀린다", P["dim"])
    d.arrow(71.4, 6.4, 20, 16.4)
    label(42, 7.2, "관리자가 Enabled를 다시 켠다")

    # 옛 글의 방법
    d.arrow(80, 15.6, 90, 15.6, color=P["orange"], lw=1.8, rad=-1.1, ls="--")
    label(85, 24.6, "attack-detection을 DELETE:\n횟수만 0이 되고 잠긴 채다", P["orange"], size=9.4)


diagram("15-lock-states", draw, w=10.5, h=4.7, ymax=47)
