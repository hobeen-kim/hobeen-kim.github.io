"""31장 2절: 딸기가 매달린 모양에 따라 로봇이 딴 비율. Tituaña 외(2024) 표 3의 값(플로리다 노지, 626알)."""
from _common import diagram

# 이름, 알의 수, 첫 번째와 두 번째와 세 번째 손에 딴 비율 [%]
KINDS = [
    ("혼자 달림\n드러남", 200, (77.50, 12.00, 4.50)),
    ("붙어 달림\n드러남", 58, (46.55, 34.48, 3.45)),
    ("혼자 달림\n잎에 가림", 131, (54.20, 20.61, 3.82)),
    ("성기게 모임\n잎에 가림", 93, (35.48, 18.28, 5.38)),
    ("붙어 달림\n잎에 가림", 144, (13.89, 15.97, 7.64)),
]


def draw(d):
    P = d.P
    ax = d.chart("", "로봇이 딴 비율(%)", rect=(0.075, 0.175, 0.80, 0.775), xlim=(-0.5, 4.32), ylim=(0, 104),
                 xticks=range(5), yticks=[0, 20, 40, 60, 80, 100], grid=True)
    colors = (P["accent"], P["orange"], P["violet"])
    for i, (name, n, parts) in enumerate(KINDS):
        base = 0
        for v, c in zip(parts, colors):
            ax.bar(i, v, 0.56, bottom=base, color=c, edgecolor=P["bg"], lw=1.4, zorder=3)
            base += v
        ax.text(i, base + 2.0, f"{base:.0f} %", color=P["text"], fontsize=12.5, ha="center", va="bottom")
    ax.set_xticklabels([k[0] for k in KINDS], color=P["text"], fontsize=11, linespacing=1.35)
    ax.tick_params(axis="x", length=0, pad=6)
    base = 0
    for v, c, who in zip(KINDS[-1][2], colors, ("첫 번째 손", "두 번째 손", "세 번째 손")):
        ax.text(4.37, base + v / 2, who, color=c, fontsize=11.5, ha="left", va="center", clip_on=False)
        base += v


diagram("31-hidden-berries", draw, w=10.6, h=4.9)
