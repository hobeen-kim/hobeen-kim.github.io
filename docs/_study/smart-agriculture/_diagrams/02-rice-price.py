"""2장 3절: 산지 쌀 가격(국가데이터처, 해마다 4분기 평균. 2025년산 논벼 생산비조사 보도자료)."""
from _common import diagram

PRICE = {2020: 53456, 2021: 52198, 2022: 45455, 2023: 50699, 2024: 46175, 2025: 57735}


def draw(d):
    P = d.P
    ax = d.chart("해(10월부터 12월까지의 평균)", "산지 쌀 가격(원/20 kg)", rect=(0.095, 0.145, 0.88, 0.82), xlim=(2019.4, 2025.6), ylim=(0, 66000),
                 xticks=list(PRICE), yticks=[0, 20000, 40000, 60000], grid=True)
    ax.set_yticklabels(["0", "20,000", "40,000", "60,000"])
    for year, won in PRICE.items():
        hot = year >= 2024
        ax.bar(year, won, width=0.58, color=P["accent"] if hot else P["blue"], edgecolor=P["edge"], lw=1.2, zorder=3)
        ax.text(year, won + 1500, f"{won:,}", color=P["text"], fontsize=11.5, ha="center", va="bottom", zorder=4,
                bbox=dict(boxstyle="square,pad=0.08", fc=P["bg"], ec="none"))


diagram("02-rice-price", draw, w=10.2, h=4.4)
