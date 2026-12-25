"""11장 4절: 같은 두 묶음의 논을 Sentinel-1 레이더로 잰 곡선(VH, 12일 간격, 2026년 4~11월).

아래 눈금은 Sentinel-2가 들의 90퍼센트 넘게를 맑게 본 날이다.
"""
from importlib import import_module

from _common import diagram

day = import_module("11-ndvi-year").day
RADAR = """04-02 -15.7 -16.6 04-14 -13.1 -16.5 04-26 -18.8 -18.2 05-20 -22.1 -13.3 06-01 -23.1 -16.4 06-13 -22.2 -19.2
06-25 -18.7 -16.7 07-02 -19.3 -20.5 07-14 -18.1 -16.5 07-26 -17.7 -16.4 08-07 -17.0 -15.6 08-19 -16.5 -15.7
08-31 -13.8 -14.5 09-12 -16.7 -15.4 09-24 -17.1 -14.9 10-06 -16.2 -13.9 10-18 -14.8 -13.6 10-30 -15.6 -16.1
11-11 -15.5 -15.7 11-23 -15.2 -14.9""".split()
CLEAR = """04-08 04-11 04-16 04-21 04-26 04-28 05-01 05-06 05-16 05-18 05-31 06-07 06-15 06-25 06-30 08-04 09-05 09-08
09-13 09-18 09-23 10-08 10-15 10-23 10-28 11-02 11-07 11-12 11-22 11-27""".split()


def draw(d):
    P = d.P
    x = [day(t) for t in RADAR[::3]]
    rice, soy = ([float(v) for v in RADAR[k::3]] for k in (1, 2))
    ax = d.chart("", "되돌아온 전파의 세기(dB)", rect=(0.075, 0.09, 0.91, 0.86), xlim=(day("03-30"), day("11-30")), ylim=(-26.4, -11.4),
                 xticks=[day(f"{m:02d}-01") for m in range(4, 12)], yticks=[-24, -22, -20, -18, -16, -14, -12])
    ax.set_xticklabels([f"{m}월" for m in range(4, 12)])
    ax.axvspan(day("06-30"), day("08-04"), color=P["gray"], lw=0, zorder=0)
    ax.text((day("06-30") + day("08-04")) / 2, -12.0, "맑은 날이 없던 35일", color=P["dim"], fontsize=10.5, ha="center", va="center")
    ax.plot(x, soy, color=P["orange"], lw=2.2, marker="o", ms=5, zorder=3)
    ax.plot(x, rice, color=P["accent"], lw=2.2, marker="o", ms=5, zorder=3)
    ax.vlines([day(t) for t in CLEAR], -26.4, -25.3, color=P["violet"], lw=2.2, zorder=2)
    ax.text(day("08-30"), -24.5, "눈금: Sentinel-2가 맑게 본 날", color=P["violet"], fontsize=10.5, ha="center", va="center")
    ax.text(day("05-22"), -12.3, "겨울작물 뒤 콩으로 보이는 논", color=P["orange"], fontsize=11.5, ha="center", va="center")
    ax.text(day("05-06"), -23.0, "벼로 보이는 논", color=P["accent"], fontsize=11.5, ha="center", va="center")
    note = dict(color=P["text"], fontsize=11, ha="center", va="center")
    line = dict(arrowstyle="-|>", color=P["dim"], lw=1.3)
    ax.annotate("벼가 물 위로 자라며 밝아진다", (day("07-15"), -18.35), (day("08-10"), -20.6), arrowprops=line, **note)


if __name__ == "__main__":
    diagram("11-radar", draw, w=11.4, h=5.2)
