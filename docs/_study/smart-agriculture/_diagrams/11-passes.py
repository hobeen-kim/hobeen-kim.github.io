"""11장 4절: 2026년 1월 1일부터 12월 22일까지 김제 들 위를 지나간 Sentinel-2와 맑게 보인 날.

별표는 고른 들(2.4 km x 2.4 km)의 90퍼센트 넘게가 구름 없이 보인 날이다. Sentinel-2 L2A의 장면 분류로 셌다.
"""
from _common import diagram

PASSES = {
    1: "1 6* 8* 11* 16 21 26 31*", 2: "5 10 15 20* 25*", 3: "2 7 9 12* 17* 19* 22 27*",
    4: "1 6 8* 11* 16* 21* 26* 28*", 5: "1* 6* 11 16* 18* 21 26 31*", 6: "5 7* 10 15* 20 25* 27 30*",
    7: "5 10 15 20 25 27 30", 8: "4* 9 14 16 19 24 29", 9: "3 5* 8* 13* 18* 23* 25 28",
    10: "3 8* 13 15* 18 23* 28*", 11: "2* 4 7* 12* 17 22* 24 27*", 12: "2 7 12 14 17 22",
}


def draw(d):
    P = d.P
    ax = d.chart("날짜(일)", rect=(0.065, 0.12, 0.78, 0.80), xlim=(0, 31.8), ylim=(12.7, 0.3), xticks=[1, 5, 10, 15, 20, 25, 30], yticks=[])
    ax.axhspan(6.55, 7.45, color=P["brown"], lw=0, zorder=0)
    seen = total = 0
    for month, days in PASSES.items():
        days = days.split()
        clear = [int(x[:-1]) for x in days if x.endswith("*")]
        cloudy = [int(x) for x in days if not x.endswith("*")]
        seen, total = seen + len(clear), total + len(days)
        ax.scatter(cloudy, [month] * len(cloudy), s=88, facecolor="none", edgecolor=P["dim"], lw=1.4, zorder=3)
        ax.scatter(clear, [month] * len(clear), s=96, facecolor=P["accent"], edgecolor=P["accent"], lw=1.4, zorder=3)
        ax.text(-0.5, month, f"{month}월", color=P["text"], fontsize=11, ha="right", va="center", clip_on=False)
        ax.text(33.0, month, f"{len(days)}번 가운데 {len(clear)}번", color=P["text"], fontsize=11, ha="left", va="center", clip_on=False)
    print("지나간 날", total, "맑은 날", seen)
    ax.scatter([10.2], [-0.35], s=96, facecolor=P["accent"], edgecolor=P["accent"], clip_on=False)
    ax.text(10.9, -0.35, "맑게 보인 날", color=P["text"], fontsize=11, ha="left", va="center", clip_on=False)
    ax.scatter([18.2], [-0.35], s=88, facecolor="none", edgecolor=P["dim"], lw=1.4, clip_on=False)
    ax.text(18.9, -0.35, "구름이 가린 날", color=P["text"], fontsize=11, ha="left", va="center", clip_on=False)


diagram("11-passes", draw, w=10.6, h=5.4)
