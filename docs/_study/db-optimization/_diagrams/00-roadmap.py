"""README 학습 로드맵: 12장을 네 부의 흐름으로 (light/dark PNG)."""
from _common import diagram

TITLE_H = 4.6   # 상자 위쪽 제목 줄 영역
PITCH = 2.8     # 장 한 줄 간격
PAD = 1.4       # 상자 아래 여백
BW = 43.6       # 상자 너비
XS = [1.2, 55.2]
GAP_ROW = 6.0   # 1행과 2행 사이
MARGIN = 1.2

QUERY = [(1, "슬로우 쿼리 진단"), (2, "인덱스가 안 타는 경우"), (3, "N+1 쿼리 문제"),
         (4, "쿼리 리팩토링")]
SCHEMA = [(5, "Soft Delete와 아카이빙"), (6, "반정규화 실전")]
INFRA = [(7, "캐시와 Redis"), (8, "커넥션 관리"), (9, "DB 마이그레이션")]
OPS = [(10, "모니터링 지표"), (11, "PostgreSQL 운영"), (12, "MySQL InnoDB 튜닝")]


def box_h(n):
    return TITLE_H + n * PITCH + PAD


def group(d, x, top, title, chapters, fc):
    """위쪽 y가 top인 묶음 상자를 그리고 (아래 y, 위 y)를 돌려준다."""
    P = d.P
    h = box_h(len(chapters))
    d.box(x, top - h, BW, h, fc)
    d.text(x + BW / 2, top - 2.45, title, size=12.5, weight="bold")
    for i, (no, name) in enumerate(chapters):
        cy = top - TITLE_H - PITCH * (i + 0.5)
        d.text(x + 9.0, cy, str(no), size=11, color=P["accent"], weight="bold", ha="right")
        d.text(x + 10.6, cy, name, size=11, ha="left")
    return top - h, top


ROW2_H = max(box_h(len(INFRA)), box_h(len(OPS)))
YMAX = MARGIN + box_h(len(QUERY)) + GAP_ROW + ROW2_H + MARGIN


def draw(d):
    P = d.P
    top1 = YMAX - MARGIN

    # 1행: 쿼리 최적화 → 스키마 최적화 (위쪽을 맞춘다)
    q_bottom, _ = group(d, XS[0], top1, "쿼리 최적화", QUERY, P["blue"])
    s_bottom, _ = group(d, XS[1], top1, "스키마 최적화", SCHEMA, P["green"])
    ay = top1 - box_h(len(SCHEMA)) / 2
    d.arrow(XS[0] + BW + 0.5, ay, XS[1] - 0.5, ay)

    # 2행: 인프라 최적화(오른쪽) → 모니터링과 운영(왼쪽)
    top2 = q_bottom - GAP_ROW
    i_bottom, i_top = group(d, XS[1], top2, "인프라 최적화", INFRA, P["purple"])
    group(d, XS[0], top2, "모니터링과 운영", OPS, P["brown"])
    cx = XS[1] + BW / 2
    d.arrow(cx, s_bottom - 0.5, cx, i_top + 0.5)
    by = (i_bottom + i_top) / 2
    d.arrow(XS[1] - 0.5, by, XS[0] + BW + 0.5, by)


diagram("00-roadmap", draw, w=9.6, h=9.6 * YMAX / 100, xmax=100, ymax=YMAX)
