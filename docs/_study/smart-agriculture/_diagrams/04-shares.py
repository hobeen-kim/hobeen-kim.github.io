"""4장 2절: 민지네 땅과 일손과 소득을 벼, 콩, 딸기가 나눠 갖는 몫.

2장의 어림(전국 평균 10a 값에 민지네 넓이를 곱한 것, 2025년 농산물소득자료집)을 몫으로 바꾼 것이다.
"""
from _common import diagram

SHARES = (("땅", (4.0, 1.5, 0.192)), ("일손", (360, 260, 1584)), ("소득", (2945, 648, 3152)))
CROPS = (("벼", "accent"), ("콩", "orange"), ("딸기", "violet"))


def draw(d):
    P = d.P
    ax = d.chart(rect=(0.075, 0.03, 0.90, 0.94), xlim=(0, 100), ylim=(-0.42, 2.62), xticks=[], yticks=[])
    ax.spines["bottom"].set_visible(False)        # 몫을 막대에 바로 적었으니 눈금은 없앤다
    for row, (name, values) in enumerate(SHARES):
        y, left = 2 - row, 0.0
        ax.text(-1.6, y, name, color=P["text"], fontsize=13, fontweight="bold", ha="right", va="center")
        for (crop, color), value in zip(CROPS, values):
            share = value / sum(values) * 100
            ax.barh(y, share, left=left, height=0.56, color=P[color], edgecolor=P["bg"], lw=1.6)
            middle = left + share / 2
            if share > 6:
                ax.text(middle, y, f"{share:.0f} %", color=P["bg"], fontsize=12.5, ha="center", va="center")
            else:
                ax.text(98.3, y + 0.42, f"{share:.1f} %", color=P[color], fontsize=12.5, ha="center", va="center")
            if row == 0:
                x = middle if share > 6 else 93.2
                ax.text(x, y + 0.42, crop, color=P[color], fontsize=12.5, ha="center", va="center")
            left += share


if __name__ == "__main__":
    for name, values in SHARES:
        print(name, [f"{v / sum(values):.1%}" for v in values])
    diagram("04-shares", draw, w=11, h=3.3)
