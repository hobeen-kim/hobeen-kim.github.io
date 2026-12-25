"""35장 2절: 드론을 사서 직접 뿌릴 때와 맡길 때 한 해에 드는 돈.

유홍규 등 2021(한국산학기술학회논문지 22권 12호)의 표 9: 드론을 갖는 데 한 해 720만 8천 원, 뿌리는 데 1 ha에 3만 2천 원,
맡기면 1 ha에 7만 7천 원. 한 번 뿌린 넓이로 세므로 논 4 ha에 세 번이면 12 ha다.
"""
from _common import diagram

FIX, VAR, OUT = 720.8, 3.2, 7.7            # 만 원
own = lambda ha: FIX + VAR * ha
hire = lambda ha: OUT * ha
EVEN = FIX / (OUT - VAR)


def draw(d):
    P = d.P
    ax = d.chart("한 해에 뿌리는 넓이(ha, 논 1 ha에 세 번이면 3 ha로 센다)", "한 해에 드는 돈(만 원)", rect=(0.085, 0.145, 0.80, 0.83),
                 xlim=(0, 222), ylim=(0, 1700), xticks=[0, 40, 80, 120, 160, 200], yticks=[0, 400, 800, 1200, 1600], grid=True)
    xs = [0, 200]
    ax.plot(xs, [own(x) for x in xs], color=P["accent"], lw=2.6, zorder=4)
    ax.plot(xs, [hire(x) for x in xs], color=P["orange"], lw=2.6, zorder=4)
    ax.text(203, own(200) - 8, "사서 직접", fontsize=12, color=P["accent"], va="center", clip_on=False)
    ax.text(203, hire(200) + 18, "맡기기", fontsize=12, color=P["orange"], va="center", clip_on=False)

    ax.plot([EVEN, EVEN], [0, own(EVEN)], color=P["edge"], lw=1.2, ls="--", zorder=3)
    ax.plot([EVEN], [own(EVEN)], "o", ms=8, color=P["text"], zorder=6)
    ax.text(EVEN - 3, own(EVEN) + 85, "160 ha에서 같아진다", fontsize=12, color=P["text"], ha="right", va="center")

    ax.plot([12, 12], [hire(12), own(12)], color=P["edge"], lw=1.2, ls="--", zorder=3)
    ax.plot([12], [own(12)], "o", ms=7, color=P["accent"], zorder=6)
    ax.plot([12], [hire(12)], "o", ms=7, color=P["orange"], zorder=6)
    ax.text(8, own(12) + 215, f"민지네(12 ha)가 사면 {own(12):.0f}만 원", fontsize=12, color=P["text"], ha="left", va="center")
    ax.text(20, hire(12) - 24, f"맡기면 {hire(12):.0f}만 원", fontsize=12, color=P["text"], ha="left", va="center")
    print("본전", round(EVEN, 1), "ha, 민지네", round(own(12), 1), round(hire(12), 1))


if __name__ == "__main__":
    diagram("35-drone-breakeven", draw, w=10.2, h=4.9)
