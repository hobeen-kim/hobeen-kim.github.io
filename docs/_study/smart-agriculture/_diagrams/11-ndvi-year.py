"""11장 3절: 김제 평야의 한 들에서 두 묶음의 논이 2026년에 그린 NDVI 곡선(Sentinel-2).

한 해 흐름이 비슷한 화소끼리 묶은 다음(k-평균) 구름에 가리지 않은 화소만 평균했다. 벼로 보이는 논 39 ha,
겨울작물 뒤 콩으로 보이는 논 32 ha. 묶음의 60퍼센트 넘게 보인 날만 점을 찍었다.
"""
import datetime as dt

from _common import diagram

RICE = """01-06 .259 01-08 .253 01-11 .183 01-31 .191 02-20 .205 02-25 .183 03-12 .195 03-17 .182 03-19 .252 03-22 .197
03-27 .185 04-08 .220 04-11 .224 04-16 .251 04-21 .257 04-26 .176 04-28 .136 05-01 .143 05-06 .126 05-16 .052 05-18 .066
05-31 .187 06-07 .184 06-15 .361 06-25 .611 06-30 .683 07-15 .787 08-04 .809 08-14 .755 08-24 .809 09-05 .778 09-08 .735
09-13 .670 09-18 .652 09-23 .594 10-08 .401 10-15 .272 10-23 .248 10-28 .305 11-02 .304 11-07 .344 11-12 .310 11-22 .394
11-27 .326"""
SOY = """01-06 .191 01-08 .187 01-11 .133 01-31 .140 02-20 .143 02-25 .129 03-12 .175 03-17 .166 03-27 .224 04-08 .475
04-11 .517 04-16 .646 04-21 .656 04-26 .747 04-28 .788 05-01 .791 05-06 .791 05-16 .813 05-18 .806 05-31 .476 06-07 .177
06-15 .130 06-25 .278 06-30 .244 07-15 .599 08-04 .838 08-24 .901 09-05 .920 09-08 .901 09-13 .883 09-18 .905 09-23 .839
10-08 .706 10-15 .474 10-23 .337 10-28 .297 11-02 .255 11-07 .248 11-12 .213 11-22 .245 11-27 .208 12-12 .274"""


def day(mmdd):
    m, d = map(int, mmdd.split("-"))
    return dt.date(2026, m, d).timetuple().tm_yday


def series(s):
    w = s.split()
    return [day(x) for x in w[::2]], [float(x) for x in w[1::2]]


def draw(d):
    P = d.P
    ticks = [day(f"{m:02d}-01") for m in range(1, 13)]
    ax = d.chart("", "NDVI", rect=(0.07, 0.09, 0.915, 0.86), xlim=(1, 352), ylim=(-0.04, 1.04), xticks=ticks,
                 yticks=[0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_xticklabels([f"{m}월" for m in range(1, 13)])
    ax.axvspan(day("06-30"), day("08-04"), color=P["gray"], lw=0, zorder=0)
    ax.text((day("06-30") + day("08-04")) / 2, 0.985, "맑은 날이\n없던 35일", color=P["dim"], fontsize=10.5, ha="center", va="center", linespacing=1.3)
    for s, color in ((RICE, "accent"), (SOY, "orange")):
        ax.plot(*series(s), color=P[color], lw=2.2, marker="o", ms=4.2, zorder=3)
    ax.text(day("04-05"), 0.90, "겨울작물 뒤\n콩으로 보이는 논", color=P["orange"], fontsize=11.5, ha="center", va="center", linespacing=1.35)
    ax.text(day("07-16"), 0.865, "벼로 보이는 논", color=P["accent"], fontsize=11.5, ha="center", va="center")
    note = dict(color=P["text"], fontsize=11, ha="center", va="center", linespacing=1.35)
    line = dict(arrowstyle="-|>", color=P["dim"], lw=1.3)
    ax.annotate("물을 댔다", (day("05-15"), 0.045), (day("04-12"), 0.045), arrowprops=line, **note)
    ax.annotate("밀이나 보리를\n거두고 갈았다", (day("06-16"), 0.12), (day("07-18"), 0.09), arrowprops=line, **note)
    ax.annotate("벼가 익는다", (day("09-12"), 0.665), (day("08-19"), 0.50), arrowprops=line, **note)
    ax.annotate("콩잎이 진다", (day("10-13"), 0.56), (day("11-12"), 0.68), arrowprops=line, **note)


if __name__ == "__main__":
    diagram("11-ndvi-year", draw, w=11.4, h=5.2)
