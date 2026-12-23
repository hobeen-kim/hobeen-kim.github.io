"""CH97 4절 네 장비의 기록을 방화벽의 시계에 맞춘 시간표. 값은 본문 4절의 기록과 같다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 37
X0, PER_MIN = 19.0, 1.96         # 03:20이 놓이는 자리와 1분의 폭
LANES = [("라우터 R1", "그대로", 29.6), ("거래처의 PC", "+9시간", 22.0),
         ("방화벽", "기준", 14.4), ("ftp", "+6분 12초", 6.8)]


def at(clock):
    h, m, s = (int(v) for v in clock.split(":"))
    return X0 + ((h - 3) * 60 + m - 20 + s / 60) * PER_MIN


def draw(d):
    P, ax = d.P, d.ax
    y_of = {name: y for name, _, y in LANES}
    for m in range(20, 61, 10):
        x = at(f"03:{m}:00")
        ax.plot([x, x], [3.4, 34.4], color=P["edge"], lw=0.8, ls=(0, (2, 5)), zorder=1)
        d.text(x, 1.6, f"0{3 + m // 60}:{m % 60:02d}", size=SIZE - 1, color=P["dim"])
    for name, shift, y in LANES:
        d.text(1.0, y + 1.2, name, size=SIZE, weight="bold", ha="left")
        d.text(1.0, y - 1.3, shift, size=SIZE - 1, ha="left", color=P["accent"])

    def when(clock, lane, dy=3.1, ha="center"):
        d.text(at(clock), y_of[lane] + dy, clock, size=SIZE - 1, color=P["dim"], ha=ha)

    def bar(a, b, lane, fc, ec, label=None):
        x1, x2, y = at(a), at(b), y_of[lane]
        d.box(x1, y - 1.8, x2 - x1, 3.6, P[fc], ec=P[ec], r=0.01, lw=1.8)
        if label:
            d.text((x1 + x2) / 2, y, label, size=SIZE - 0.5)

    # 바로 두드리다 막힘
    x, y = at("03:21:46"), y_of["라우터 R1"]
    ax.plot([x], [y], marker="o", ms=9, color=P["orange"], zorder=6)
    ax.text(x + 1.6, y, "198.51.100.23이 21번 포트를 두드리다 막힘", fontsize=SIZE - 0.5, color=P["text"],
            ha="left", va="center", zorder=5, bbox=dict(facecolor=P["bg"], edgecolor="none", pad=2.0))
    when("03:21:46", "라우터 R1")

    # 거래처의 PC로 돌아 들어감
    bar("03:34:10", "03:41:55", "거래처의 PC", "gray", "edge", "로그온 실패")
    bar("03:42:08", "03:58:40", "거래처의 PC", "brown", "orange", "198.51.100.23이 원격 데스크톱으로 씀")
    when("03:34:10", "거래처의 PC")
    when("03:42:08", "거래처의 PC", ha="left")
    when("03:58:40", "거래처의 PC", ha="right")

    # 같은 접속을 적은 두 장비
    bar("03:49:30", "03:51:01", "방화벽", "brown", "orange")
    bar("03:49:36", "03:50:27", "ftp", "brown", "orange")
    d.text(at("03:51:01") + 1.4, y_of["방화벽"], "21번 연결", size=SIZE - 0.5, ha="left")
    d.text(at("03:51:01") + 1.4, y_of["ftp"], "명단 셋이 나감", size=SIZE - 0.5, ha="left")
    d.text(at("03:49:30") - 1.4, y_of["방화벽"], "03:49:30", size=SIZE - 1, color=P["dim"], ha="right")
    d.text(at("03:49:30") - 1.4, y_of["ftp"], "03:49:36", size=SIZE - 1, color=P["dim"], ha="right")
    mid = at("03:50:02")
    d.arrow(mid, y_of["거래처의 PC"] - 2.0, mid, y_of["방화벽"] + 2.0, color=P["orange"])
    d.arrow(mid, y_of["방화벽"] - 2.0, mid, y_of["ftp"] + 2.0, color=P["orange"])


diagram("97-incident-timeline", draw, w=11, h=YMAX * 0.112, ymax=YMAX)
