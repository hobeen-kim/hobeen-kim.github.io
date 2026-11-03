"""10장: 요청 100개를 빠른 순으로 줄 세웠을 때 p50, p95, p99, 최대, 평균의 위치.

데이터: 20ms 90개, 80ms 5개, 300ms 4개, 3000ms 1개 (PostgreSQL 18 percentile_disc로 계산:
평균 64.0ms, p50 20ms, p95 80ms, p99 300ms, 최대 3000ms).
"""
import math

from _common import diagram

TIMES = [20] * 90 + [80] * 5 + [300] * 4 + [3000]


def xpos(i):            # i: 1~100 (줄 선 순서)
    return 12 + (i - 1) * 0.82


def ypos(ms):           # 로그 눈금: 10ms → 6, 100ms → 17, 1000ms → 28
    return 6 + (math.log10(ms) - 1) * 11


def draw(d):
    P = d.P
    ax = d.ax
    base = 4.0
    # 눈금선
    for ms, label in ((10, "10ms"), (100, "100ms"), (1000, "1000ms")):
        y = ypos(ms)
        ax.plot([11.2, 94], [y, y], color=P["edge"], lw=0.6, alpha=0.5, zorder=1)
        d.text(10.6, y, label, size=8.8, color=P["dim"], ha="right")
    ax.plot([11.2, 94], [base, base], color=P["edge"], lw=1.0, zorder=1)

    color = {20: P["dim"], 80: P["violet"], 300: P["orange"], 3000: P["orange"]}
    for i, ms in enumerate(TIMES, start=1):
        x = xpos(i)
        ax.add_patch(__import__("matplotlib.patches", fromlist=["Rectangle"]).Rectangle(
            (x - 0.31, base), 0.62, ypos(ms) - base, facecolor=color[ms], edgecolor="none", zorder=3))

    # 평균선
    ym = ypos(64)
    ax.plot([11.2, 94], [ym, ym], color=P["accent"], lw=1.4, ls="--", zorder=4)
    d.text(97, ym, "평균\n64ms", size=9.2, color=P["accent"])

    # 백분위 표시
    marks = [(50, "p50 = 20ms (50번째)", 40.5, "center"),
             (95, "p95 = 80ms (95번째)", 37.0, "right"),
             (99, "p99 = 300ms (99번째)", 42.5, "right")]
    for i, label, ly, ha in marks:
        x = xpos(i)
        ax.plot([x, x], [ypos(TIMES[i - 1]) + 0.4, ly - 1.3], color=P["text"], lw=1.0, ls=":", zorder=4)
        lx = x if ha == "center" else x - 0.6
        d.text(lx, ly, label, size=9.6, ha=ha, weight="bold")
    xm = xpos(100)
    d.text(xm + 1.0, ypos(3000) + 0.6, "최대\n3000ms\n(100번째)", size=8.8, ha="left", color=P["orange"])

    # 무리 이름
    d.text(xpos(45), ypos(20) + 2.6, "90명: 20ms", size=9.2, color=P["dim"])
    d.text(xpos(93), ypos(80) + 2.4, "5명: 80ms", size=8.8, color=P["violet"], ha="right")
    d.text(xpos(95) - 0.9, ypos(300) + 1.4, "4명: 300ms", size=8.8, color=P["orange"], ha="right")
    d.text(52, 1.6, "요청 100개 (빠른 순으로 줄 세움)", size=9.5, color=P["dim"])


diagram("10-percentile-lineup", draw, w=12, h=5.6, xmax=100, ymax=46.67)
