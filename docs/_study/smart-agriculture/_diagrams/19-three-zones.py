"""19장 1절: 구역마다 모자란 만큼만 비료로 채우는 셈과, 논마다 나를 요소의 양.

벼가 빨아들일 질소 5.0 kg/10a에서 흙이 대 주는 양을 빼고 이용률 0.68로 나눈다. 흙이 대 주는 양 2.5~4.0과 이용률
53~83 %(가운데 68)는 김민호 등 2006의 범위다. 논의 배치와 번호는 18-ten-fields.py와 같다.
"""
from _common import diagram, plt

WANT, TAKE = 5.0, 0.68
ZONES = {"가": ("메마른 쪽", 2.5, (5, 10)), "나": ("가운데", 3.2, (3, 4, 7, 8, 9)), "다": ("기름진 쪽", 4.0, (1, 2, 6))}
FILL = {"가": "chip", "나": "green", "다": "accent"}
PATH = 14


def dose(soil):
    return (WANT - soil) / TAKE                  # kg/10a


def urea(soil):
    return dose(soil) * 4 / 0.46                 # 0.4 ha 한 필지에 나를 요소 [kg]


def draw(d):
    P = d.P
    ax = d.chart("벼가 빨아들일 질소(kg/10a)", "", rect=(0.115, 0.15, 0.36, 0.70), xlim=(0, 6.9), ylim=(-0.62, 2.62),
                 xticks=[0, 1, 2, 3, 4, 5], yticks=[])
    for i, (z, (name, soil, _)) in enumerate(ZONES.items()):
        y = 2 - i
        ax.barh(y, soil, height=0.46, color=P["green"], edgecolor=P["edge"], lw=1.1, zorder=3)
        ax.barh(y, WANT - soil, left=soil, height=0.46, color=P["orange"], edgecolor=P["edge"], lw=1.1, zorder=3)
        ax.text(soil / 2, y, f"흙 {soil:.1f}", fontsize=11, color=P["text"], ha="center", va="center", zorder=5)
        ax.text(soil + (WANT - soil) / 2, y, f"{WANT - soil:.1f}", fontsize=11, color=P["bg"], ha="center", va="center", zorder=5)
        ax.text(-0.15, y + 0.11, f"{z} 구역", fontsize=11.5, color=P["text"], ha="right", va="center", clip_on=False)
        ax.text(-0.15, y - 0.16, name, fontsize=10, color=P["dim"], ha="right", va="center", clip_on=False)
        ax.text(5.14, y, f"{dose(soil):.1f} 뿌린다", fontsize=11.5, color=P["orange"], ha="left", va="center", zorder=5)
    ax.plot([WANT, WANT], [-0.62, 2.42], color=P["dim"], lw=1.4, ls=(0, (4, 3)), zorder=2)
    ax.text(WANT, 2.46, "목표 5.0", fontsize=10.5, color=P["dim"], ha="center", va="bottom")

    m = d.fig.add_axes((0.535, 0.065, 0.455, 0.80))
    m.set_xlim(-1, 201)
    m.set_ylim(201 + PATH, -1)
    m.set_aspect("equal")
    m.axis("off")
    for z, (_, soil, fields) in ZONES.items():
        ink = P["bg"] if z == "다" else P["text"]
        for n in fields:
            c, top = (n - 1) % 5, 0 if n <= 5 else 100 + PATH
            m.add_patch(plt.Rectangle((c * 40, top), 40, 100, facecolor=P[FILL[z]], edgecolor=P["edge"], lw=1.2, zorder=2))
            m.text(c * 40 + 20, top + 27, f"{n}번", fontsize=10.5, color=ink, ha="center", va="center", zorder=4)
            m.text(c * 40 + 20, top + 50, f"{urea(soil):.0f} kg", fontsize=14, color=ink, ha="center", va="center", zorder=4)
            m.text(c * 40 + 20, top + 72, f"{z} 구역", fontsize=10.5, color=ink, ha="center", va="center", zorder=4)
    m.add_patch(plt.Rectangle((0, 100), 200, PATH, facecolor=P["gray"], edgecolor="none", zorder=1))
    d.text(29.5, 46.9, "모자란 만큼만 비료로 채운다", size=12.5)
    d.text(76.2, 46.9, "논 하나에 나를 요소", size=12.5)
    d.text(92.6, 1.4, "예시 자료", size=10, color=P["dim"], ha="right")


if __name__ == "__main__":
    total = 0
    for z, (_, soil, fields) in ZONES.items():
        total += dose(soil) * 4 * len(fields)
        print(z, "줄 양 %.2f kg/10a, 논 하나 요소 %.1f kg, 구역 질소 %.1f kg" % (dose(soil), urea(soil), dose(soil) * 4 * len(fields)))
    print("질소 합 %.1f kg, 고르게 주면 %.1f kg" % (total, 2.7 * 40))
    diagram("19-three-zones", draw, w=11, h=4.9)
