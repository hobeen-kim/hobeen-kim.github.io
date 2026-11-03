"""4장 3절 지연 조인: 인덱스 안에서 건너뛰고 테이블은 10행만 읽는다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 위: 그냥 OFFSET
    d.box(1, 37, 15, 9, P["brown"])
    d.text(8.5, 41.5, "그냥 OFFSET", size=9.4, weight="bold")
    d.box(18, 37.5, 62, 8, P["gray"], ec=P["orange"], lw=1.3)
    d.text(49, 41.5, "테이블 행 100,010개를 읽고 100,000개를 버린다", size=9, color=P["orange"])
    d.box(81, 37.5, 9, 8, P["green"], ec=P["accent"], lw=1.4)
    d.text(85.5, 41.5, "10행", size=8.8, color=P["accent"])

    d.ax.plot([1, 99], [32, 32], color=P["edge"], lw=1.0, ls=(0, (3, 3)))

    # 아래: 지연 조인
    d.box(1, 9, 15, 17, P["green"])
    d.text(8.5, 17.5, "지연 조인", size=9.4, weight="bold")
    d.text(18, 28, "1단계: 인덱스 (created_at, id)", size=9, color=P["dim"], ha="left")
    d.box(18, 21.5, 62, 5, P["chip"], ec=P["edge"], lw=1.0)
    for k in range(1, 40):
        xx = 18 + 62 * k / 40
        d.ax.plot([xx, xx], [22, 26], color=P["edge"], lw=0.5, zorder=3)
    d.ax.text(49, 24, "인덱스 항목 100,000개를 건너뛴다 (가벼움)", fontsize=8.8, color=P["text"],
              ha="center", va="center", zorder=6,
              bbox=dict(boxstyle="round,pad=0.3", facecolor=P["chip"], edgecolor="none"))
    d.box(81, 21.5, 9, 5, P["chip"], ec=P["accent"], lw=1.4)
    d.text(85.5, 24, "id 10개", size=8.4, color=P["accent"])
    d.text(18, 14.5, "2단계: PK로 테이블 읽기", size=9, color=P["dim"], ha="left")
    for k in range(10):
        x = 46 + k * 4.4
        d.box(x, 6, 3.6, 5, P["green"], ec=P["accent"], lw=1.1)
        d.arrow(85.5, 21.2, x + 1.8, 11.3, color=P["accent"], lw=0.8)
    d.text(64, 3, "테이블 행 10개만 읽는다", size=9, color=P["accent"], weight="bold")


diagram("04-deferred-join", draw, w=12, h=6, xmax=100, ymax=50)
