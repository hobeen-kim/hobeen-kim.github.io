"""CH6 5절 데이터 패턴별 반정규화 기법 선택 (light/dark PNG)."""
from _common import diagram, FancyBboxPatch


def node(d, x, y, w, h, s, fc, ec=None, color=None, size=9.4):
    d.box(x, y, w, h, fc, ec=ec)
    d.text(x + w / 2, y + h / 2, s, size=size, color=color)


def draw(d):
    P = d.P
    node(d, 1, 16.5, 15, 7, "반정규화\n기법 선택", P["blue"], size=9.8)
    d.arrow(16.2, 20, 20.8, 20)
    node(d, 21, 16.5, 13, 7, "데이터 패턴", P["purple"], size=9.8)
    rows = [(31, "집계 통계", "요약 테이블", "배치 UPSERT 구현"),
            (18, "카운트 조회 빈번", "카운터 캐시", "트리거 / Redis INCR"),
            (5, "동적 속성 스키마", "JSON 컬럼", "JSONB + GIN 인덱스")]
    for y, cond, tech, impl in rows:
        yc = y + 2.75
        d.arrow(34.2, 20, 54.8, yc, color=P["accent"], lw=1.5)
        mx, my = 44.5, (20 + yc) / 2
        d.ax.add_patch(FancyBboxPatch((mx - 6.5, my - 1.5), 13, 3.0, boxstyle="round,pad=0.02,rounding_size=0.4",
                                      linewidth=0, facecolor=P["bg"], zorder=4.5))
        d.text(mx, my, cond, size=8.6, color=P["accent"])
        node(d, 55, y, 17, 5.5, tech, P["green"], size=9.6)
        d.arrow(72.2, yc, 76.8, yc)
        node(d, 77, y, 22, 5.5, impl, P["chip"], size=9.2)


diagram("06-technique-map", draw, w=13, h=4.2, xmax=100, ymax=39)
