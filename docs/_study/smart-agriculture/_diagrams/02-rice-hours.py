"""2장 2절: 쌀 10a에 드는 일손(농축산물생산비조사, 농림축산식품 주요통계 2025).

2004년부터 남에게 맡긴 작업의 시간을 뺀다. 세는 법이 달라진 자리에서 선을 끊는다.
"""
from _common import diagram

BEFORE = {1970: 128.40, 1975: 117.60, 1980: 92.80, 1985: 85.50, 1990: 59.40, 1995: 34.70, 2000: 29.63}
AFTER = {2005: 20.81, 2010: 16.14, 2011: 14.23, 2012: 13.47, 2013: 12.68, 2014: 11.80, 2015: 10.79, 2016: 10.44, 2017: 10.19,
         2018: 11.65, 2019: 10.59, 2020: 9.90, 2021: 9.54, 2022: 9.20, 2023: 8.84, 2024: 8.58}


def draw(d):
    P = d.P
    ax = d.chart("해", "쌀 10a에 드는 시간", rect=(0.075, 0.135, 0.895, 0.83), xlim=(1968, 2027), ylim=(0, 142),
                 xticks=range(1970, 2026, 10), yticks=[0, 30, 60, 90, 120], grid=True)
    ax.axvline(2004, color=P["dim"], lw=1.2, ls=(0, (4, 3)), zorder=1)
    ax.text(2005.2, 104, "2004년부터는\n남에게 맡긴 일의\n시간을 빼고 센다", color=P["dim"], fontsize=11, va="center", linespacing=1.4,
            bbox=dict(boxstyle="square,pad=0.15", fc=P["bg"], ec="none"), zorder=2)
    for part in (BEFORE, AFTER):
        ax.plot(list(part), list(part.values()), color=P["accent"], lw=2.6, zorder=3)
    for year, value, dx, dy, ha in ((1970, 128.40, 1.6, 6, "left"), (1990, 59.40, 1.4, 5, "left"), (2024, 8.58, 0, 10, "center")):
        ax.plot([year], [value], "o", color=P["accent"], ms=6.5, zorder=4)
        ax.text(year + dx, value + dy, f"{value:.1f}시간", color=P["text"], fontsize=12, ha=ha, va="center")


diagram("02-rice-hours", draw, w=10.6, h=4.6)
