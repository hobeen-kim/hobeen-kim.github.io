"""25장 1절: 식물공장에 넣은 전기 100이 전등, 빛, 상추로 가며 줄어드는 막대.

전등의 몫 55는 일본의 2024년 조사, 전등의 솜씨는 3.0 µmol/J, 빛 1 mol에 마른 몸 0.55 g(Jin 등).
빛 알갱이 1 µmol의 에너지를 0.19 J, 마른 몸 1 g의 에너지를 17 kJ로 놓고 셈했다.
"""
from _common import diagram

LAMP = 55.0
MOL = LAMP * 0.036 * 3.0                 # 전기 100 kWh 가운데 전등이 쓴 55 kWh가 내는 빛 [100 mol]
LIGHT = MOL * 0.19 / 3.6 * 100
BODY = MOL * 0.55 * 17 / 1000 / 3.6 * 100

ROWS = [
    ("건물에 들어간 전기", 100.0, ""),
    ("전등이 쓴 전기", LAMP, "냉난방 35, 펌프와 그 밖 10"),
    ("전등에서 나온 빛", LIGHT, "전등에서 열로 24"),
    ("상추의 몸", BODY, "잎과 방에서 열로 30"),
]


def draw(d):
    P = d.P
    ax = d.chart("넣은 전기를 100으로 했을 때(%)", "", rect=(0.19, 0.17, 0.77, 0.78),
                 xlim=(0, 104), ylim=(-0.6, 3.6), xticks=[0, 20, 40, 60, 80, 100], yticks=[])
    before = 100.0
    for i, (name, left, lost) in enumerate(ROWS):
        y = 3 - i
        ax.barh(y, left, height=0.56, color=P["accent"], zorder=3)
        if before > left:
            ax.barh(y, before - left, left=left, height=0.56, color=P["orange"], alpha=0.35, zorder=2)
        ax.text(-1.6, y, name, ha="right", va="center", fontsize=11, color=P["text"])
        shown = f"{left:.1f}" if left < 10 else f"{left:.0f}"
        if left > 20:
            ax.text(left - 1.4, y, shown, ha="right", va="center", fontsize=12, color=P["bg"], zorder=5)
        else:
            ax.text(before + 1.4, y, f"남은 것 {shown}", ha="left", va="center", fontsize=12, color=P["text"])
        if lost:
            ax.text((left + before) / 2, y, lost, ha="center", va="center", fontsize=10.5, color=P["text"], zorder=5)
        before = left


print(f"빛 {LIGHT:.1f}, 상추의 몸 {BODY:.2f}")
diagram("25-energy-flow", draw, w=10.6, h=4.4)
