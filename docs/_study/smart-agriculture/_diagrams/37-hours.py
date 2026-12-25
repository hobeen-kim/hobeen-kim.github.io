"""37장 1절: 불편한 일 넷에 드는 한 해의 시간과, 장치 셋을 모두 들였을 때 줄어드는 몫.

딸기 따고 고르고 담기 (271.8 + 186.6) x 1.92, 온도와 물 (23.9 + 24.1) x 1.92, 물꼬 26.8 x 4, 트랙터는 15장의 36.2시간.
줄어드는 몫은 35장의 가정: 논물 계측기와 온실 제어기가 절반, 자동조향이 2.6시간. 한 해 전체는 2장의 2,203시간.
"""
from _common import diagram

TRACTOR = lambda lap: 10 / (2.4 * (1 - lap) * 3.5 * 0.75) * 20.5          # 겹침에 따른 한 해의 시간
PICK, GATE, CARE = (271.8 + 186.6) * 1.92, 26.8 * 4, (23.9 + 24.1) * 1.92
STEER = TRACTOR(0.10) - TRACTOR(0.03)
TOTAL = 9.0 * 40 + 17.3 * 15 + 824.8 * 1.92
ROWS = [("딸기를 따고 고르고 담기", PICK, 0), ("물꼬 열 개 돌보기", GATE, GATE / 2), ("온실의 온도와 물 맞추기", CARE, CARE / 2),
        ("트랙터 몰기", TRACTOR(0.10), STEER), ("한 해에 하는 일 모두", TOTAL, GATE / 2 + CARE / 2 + STEER)]


def hours(x):
    return f"{x:.1f}" if x < 10 else f"{x:,.0f}"


def draw(d):
    P = d.P
    ax = d.chart("한 해에 드는 시간(시간)", "", rect=(0.235, 0.135, 0.745, 0.845), xlim=(0, 2620), ylim=(-0.86, 4.55),
                 xticks=[0, 500, 1000, 1500, 2000], yticks=[])
    for i, (name, all_hours, cut) in enumerate(ROWS):
        y = 4 - i - (0.30 if i == 4 else 0)
        ax.barh(y, all_hours, height=0.5, color=P["accent"], alpha=0.42 if i == 4 else 0.85, zorder=3)
        if cut:
            ax.barh(y, cut, height=0.5, color=P["orange"], zorder=4)
        label = f"{hours(all_hours)}시간" + (f", 줄어드는 것은 {hours(cut)}시간" if cut else ", 줄어드는 것 없음")
        ax.text(min(all_hours + 26, 2229), y + (0.42 if i == 4 else 0), label, fontsize=11.5, color=P["text"],
                va="center", ha="right" if i == 4 else "left", zorder=5)
        ax.text(-34, y, name, fontsize=12, color=P["text"], ha="right", va="center", clip_on=False,
                fontweight="bold" if i == 4 else "normal")
    ax.axhline(0.47, color=P["edge"], lw=0.8, ls=(0, (4, 4)), zorder=1)
    ax.text(2600, 2.5, "주황: 계측기와 제어기와 자동조향을\n모두 들였을 때 줄어드는 시간", fontsize=11.5, color=P["orange"],
            ha="right", va="center", linespacing=1.4)
    print([(n, round(a, 1), round(c, 1)) for n, a, c in ROWS], f"{ROWS[-1][2] / TOTAL:.2%}")


diagram("37-hours", draw, w=10.6, h=4.6)
