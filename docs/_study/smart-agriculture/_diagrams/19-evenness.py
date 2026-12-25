"""19장 5절: 논 안의 수확이 흩어진 정도(변동계수). 고르게 준 논과 자리마다 달리 준 논.

최민규 등 2006(호남농업연구소 0.5 ha 논, 두 처방의 5.2와 5.8 가운데 덜 줄어든 쪽), 지정현 등 2009(경기), 이변우와 Nguyen 2005(수원).
"""
from _common import diagram

ROWS = [("호남농업연구소의 논", "2001~2003년", 8.1, 5.8), ("경기의 논", "2009년 발표", 7.8, 3.5), ("수원의 논", "2004년", 14.6, 8.1)]


def draw(d):
    P = d.P
    ax = d.chart("논 안의 수확이 흩어진 정도(변동계수, %)", "", rect=(0.225, 0.22, 0.755, 0.76), xlim=(0, 17), ylim=(-0.6, 2.85),
                 xticks=[0, 5, 10, 15], yticks=[])
    for i, (name, when, a, b) in enumerate(ROWS):
        y = 2 - i
        ax.annotate("", (b + 0.22, y), (a, y), arrowprops=dict(arrowstyle="-|>", color=P["dim"], lw=1.8, shrinkA=6, shrinkB=4), zorder=2)
        ax.scatter([a], [y], s=120, color=P["orange"], zorder=4)
        ax.scatter([b], [y], s=120, color=P["accent"], zorder=4)
        ax.text(a + 0.4, y, f"{a}", fontsize=11.5, color=P["text"], ha="left", va="center", zorder=5)
        ax.text(b - 0.4, y, f"{b}", fontsize=11.5, color=P["text"], ha="right", va="center", zorder=5)
        ax.text(-0.25, y + 0.14, name, fontsize=11.5, color=P["text"], ha="right", va="center", clip_on=False)
        ax.text(-0.25, y - 0.2, when, fontsize=10, color=P["dim"], ha="right", va="center", clip_on=False)
    ax.text(8.1, 2.42, "고르게", fontsize=11.5, color=P["orange"], ha="center", va="center")
    ax.text(5.8, 2.42, "자리마다", fontsize=11.5, color=P["accent"], ha="center", va="center")


if __name__ == "__main__":
    diagram("19-evenness", draw, w=9.4, h=3.3)
