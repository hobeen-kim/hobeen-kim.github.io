"""2장 2절: 농작업 기계화율, 벼와 밭작물(농촌진흥청 2024년 조사, 농림축산식품 주요통계 2025)."""
from _common import diagram

WORK = [("땅 갈기", 100.0, 100.0), ("약 치기", 99.8, 96.2), ("심기", 100.0, 18.2), ("거두기", 100.0, 42.9)]  # 벼, 밭


def draw(d):
    P = d.P
    ax = d.chart("기계로 하는 비율(%)", "", rect=(0.115, 0.145, 0.80, 0.83), xlim=(0, 108), ylim=(-0.75, 3.75),
                 xticks=[0, 20, 40, 60, 80, 100], yticks=[])
    for i, (work, rice, field) in enumerate(WORK):
        y = 3 - i
        ax.text(-2, y, work, color=P["text"], fontsize=12.5, ha="right", va="center", clip_on=False)
        for value, dy, color, name in ((rice, 0.19, "accent", "벼"), (field, -0.19, "orange", "밭")):
            ax.barh(y + dy, value, height=0.32, color=P[color], zorder=3)
            ax.text(value + 1.2, y + dy, f"{name} {value:g}", color=P["text"], fontsize=11, va="center")


diagram("02-mechanization", draw, w=10.2, h=4.6)
