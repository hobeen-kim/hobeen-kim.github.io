"""25장 4절: 일본의 2024년 조사에서 전등만 쓰는 곳과 햇빛을 쓰는 온실의 한 해 장부."""
from _common import diagram

ROWS = [("전등만 쓰는\n식물공장 41곳", (6, 11, 24)), ("햇빛을 쓰는\n온실 61곳", (32, 11, 18))]
NAMES = (("흑자", "accent"), ("본전", "violet"), ("적자", "orange"))


def draw(d):
    P = d.P
    ax = d.chart("답한 곳 가운데 차지하는 몫(%)", "", rect=(0.15, 0.21, 0.81, 0.66), xlim=(0, 100), ylim=(-0.55, 1.62),
                 xticks=[0, 20, 40, 60, 80, 100], yticks=[])
    for i, (name, counts) in enumerate(ROWS):
        y, x = 1 - i, 0
        ax.text(-1.6, y, name, ha="right", va="center", fontsize=11, color=P["text"])
        for (label, color), n in zip(NAMES, counts):
            share = n / sum(counts) * 100
            ax.barh(y, share, left=x, height=0.6, color=P[color], edgecolor=P["bg"], lw=1.6, zorder=3)
            ax.text(x + share / 2, y, f"{share:.0f}%", ha="center", va="center", fontsize=12, color=P["bg"], zorder=5)
            if i == 0:
                ax.text(x + share / 2, y + 0.4, label, ha="center", va="bottom", fontsize=11, color=P[color])
            x += share


diagram("25-japan-books", draw, w=10.6, h=3.6)
