"""2장 1절: 농가 수. 2025년은 조사 명부가 넓어진 값이라 선으로 잇지 않는다.

1970~2024년은 농림축산식품 주요통계 2025(국가데이터처의 총조사와 표본조사), 2025년은 농림어업총조사 확정.
"""
from _common import diagram

FARMS = {1970: 2483, 1975: 2379, 1980: 2155, 1985: 1926, 1990: 1767, 1995: 1501, 2000: 1383, 2005: 1273, 2010: 1177,
         2011: 1163, 2012: 1151, 2013: 1142, 2014: 1121, 2015: 1089, 2016: 1068, 2017: 1042, 2018: 1021, 2019: 1007,
         2020: 1035, 2021: 1031, 2022: 1023, 2023: 999, 2024: 974}          # 천 가구
CENSUS25 = 1242


def draw(d):
    P = d.P
    ax = d.chart("해", "농가(만 가구)", rect=(0.075, 0.135, 0.875, 0.83), xlim=(1968, 2031), ylim=(0, 270),
                 xticks=range(1970, 2026, 10), yticks=[0, 50, 100, 150, 200, 250], grid=True)
    years, farms = list(FARMS), [v / 10 for v in FARMS.values()]
    ax.plot(years, farms, color=P["accent"], lw=2.6, zorder=3)
    ax.plot(years[:9], farms[:9], "o", color=P["accent"], ms=4.5, zorder=4)
    ax.plot([1970, 2024], [farms[0], farms[-1]], "o", color=P["accent"], ms=6.5, zorder=4)
    ax.text(1971.8, 260, "1970년 248만 가구", color=P["text"], fontsize=11.5, va="center")
    ax.annotate("2024년 97만 가구", (2024, 95), (2012.5, 58), color=P["text"], fontsize=11.5, ha="center", va="center",
                arrowprops=dict(arrowstyle="-", color=P["dim"], lw=1.1))
    ax.plot([2025], [CENSUS25 / 10], "D", mfc=P["bg"], mec=P["orange"], mew=2.2, ms=9, zorder=5)
    ax.annotate("2025년 124만 가구\n(명부를 넓혀 다시 셌다)", (2025, 128), (2020.5, 172), color=P["orange"], fontsize=11.5,
                ha="center", va="center", linespacing=1.35, arrowprops=dict(arrowstyle="-", color=P["dim"], lw=1.1))


diagram("02-farm-count", draw, w=10.6, h=4.7)
