"""25장 2절: 달마다의 청상추 도매가격과 식물공장에서 1 kg에 드는 돈.

가격은 농림축산식품부 2024년 시설채소 온실현황의 평년 가격(가락시장, 상품 4 kg)을 4로 나눈 것이다.
"""
from _common import diagram

BOX = [23885, 15231, 14533, 12197, 12602, 22631, 46402, 46643, 38872, 28569, 11999, 14408]
PRICE = [b / 4 for b in BOX]
POWER = (1160, 2640)                     # 전기 요금: 농사용, 산업용
TOTAL = (8674, 10154)                    # 드는 돈 모두: 농사용, 산업용


def draw(d):
    P = d.P
    ax = d.chart("달", "상추 1 kg의 가격과 드는 돈(원)", rect=(0.095, 0.14, 0.745, 0.81), xlim=(0.4, 12.6), ylim=(0, 13000),
                 xticks=range(1, 13), yticks=[0, 2000, 4000, 6000, 8000, 10000, 12000])
    ax.set_yticklabels(["0", "2,000", "4,000", "6,000", "8,000", "10,000", "12,000"])
    ax.bar(range(1, 13), PRICE, width=0.62, color=P["accent"], zorder=2)
    for (lo, hi), color in ((TOTAL, "violet"), (POWER, "orange")):
        ax.axhspan(lo, hi, color=P[color], alpha=0.30, lw=0, zorder=1)
        for y in (lo, hi):
            ax.axhline(y, color=P[color], lw=1.4, zorder=4)
    for m in (4, 8):
        ax.text(m, PRICE[m - 1] + 180, f"{PRICE[m - 1]:,.0f}", ha="center", va="bottom", fontsize=10.5,
                color=P["text"], zorder=6)
    side = dict(transform=ax.get_yaxis_transform(), va="center", ha="left", fontsize=10.5)
    ax.text(1.015, sum(TOTAL) / 2, "드는 돈 모두\n농사용 8,674\n산업용 10,154", color=P["violet"], **side)
    ax.text(1.015, sum(POWER) / 2, "그 가운데 전기\n농사용 1,160\n산업용 2,640", color=P["orange"], **side)
    ax.text(0.7, 11900, "막대: 청상추 도매가격(평년)", fontsize=11, color=P["accent"], va="center")


diagram("25-price-month", draw, w=10.6, h=4.9)
