"""README 학습 로드맵: 25장을 일곱 부의 흐름으로 (light/dark PNG)."""
from _common import diagram

TITLE_H = 4.6   # 상자 위쪽 제목 줄 영역
PITCH = 2.8     # 장 한 줄 간격
PAD = 1.4       # 상자 아래 여백
BW = 28.6       # 상자 너비
XS = [1.2, 35.7, 70.2]
GAP_ROW = 5.5   # 1행과 2행 사이
GAP_STACK = 4.6  # 가운데 열에 쌓은 두 상자 사이
MARGIN = 1.2

BASICS = [(1, "데이터베이스란"), (2, "관계형 모델")]
SQL = [(3, "DDL과 DCL"), (4, "SQL 기초"), (5, "JOIN"), (6, "서브쿼리"),
       (7, "집계와 GROUP BY"), (8, "윈도우 함수"), (9, "뷰, 프로시저, 트리거")]
DESIGN = [(10, "정규화"), (11, "데이터 모델링")]
STORAGE = [(12, "저장 구조와 버퍼 풀"), (13, "인덱스의 구조")]
QUERY = [(14, "실행 계획"), (15, "조인 알고리즘"), (16, "인덱스 설계"), (17, "쿼리 튜닝")]
TX = [(18, "트랜잭션과 ACID"), (19, "격리 수준"), (20, "락, MVCC, 데드락"),
      (21, "낙관적 락과 비관적 락")]
OPS = [(22, "커넥션 풀, 파티셔닝, 복제"), (23, "DB 보안"), (24, "분산 데이터베이스"),
       (25, "데이터 웨어하우스")]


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
        d.text(x + 6.0, cy, str(no), size=11, color=P["accent"], weight="bold", ha="right")
        d.text(x + 7.6, cy, name, size=11, ha="left")
    return top - h, top


# 전체 높이: 1행(SQL 상자) + 행 간격 + 2행 가운데 열(상자 두 개)
YMAX = (MARGIN + box_h(len(SQL)) + GAP_ROW
        + box_h(len(QUERY)) + GAP_STACK + box_h(len(TX)) + MARGIN)


def draw(d):
    P = d.P
    top1 = YMAX - MARGIN

    # 1행: 기초 → SQL → 설계 (위쪽을 맞춘다)
    group(d, XS[0], top1, "기초", BASICS, P["blue"])
    sql_bottom, _ = group(d, XS[1], top1, "SQL", SQL, P["blue"])
    design_bottom, _ = group(d, XS[2], top1, "설계", DESIGN, P["green"])
    ay = top1 - box_h(2) / 2
    d.arrow(XS[0] + BW + 0.4, ay, XS[1] - 0.4, ay)
    d.arrow(XS[1] + BW + 0.4, ay, XS[2] - 0.4, ay)

    # 2행 가운데 열: 쿼리 성능, 트랜잭션과 동시성 (두 갈래)
    top2 = sql_bottom - GAP_ROW
    q_bottom, q_top = group(d, XS[1], top2, "쿼리 성능", QUERY, P["purple"])
    t_bottom, t_top = group(d, XS[1], q_bottom - GAP_STACK, "트랜잭션과 동시성", TX, P["brown"])
    q_mid = (q_bottom + q_top) / 2
    t_mid = (t_bottom + t_top) / 2
    mid = (top2 + t_bottom) / 2

    # 2행 오른쪽: 저장 구조와 인덱스, 왼쪽: 운영과 확장 (가운데 열의 중심에 맞춘다)
    s_bottom, s_top = group(d, XS[2], mid + box_h(len(STORAGE)) / 2,
                            "저장 구조와 인덱스", STORAGE, P["purple"])
    group(d, XS[0], mid + box_h(len(OPS)) / 2, "운영과 확장", OPS, P["gray"])

    # 설계 → 저장 구조와 인덱스
    cx = XS[2] + BW / 2
    d.arrow(cx, design_bottom - 0.4, cx, s_top + 0.4)
    # 저장 구조와 인덱스 → 두 갈래
    d.arrow(XS[2] - 0.4, mid + 2.2, XS[1] + BW + 0.4, q_mid)
    d.arrow(XS[2] - 0.4, mid - 2.2, XS[1] + BW + 0.4, t_mid)
    # 두 갈래 → 운영과 확장
    d.arrow(XS[1] - 0.4, q_mid, XS[0] + BW + 0.4, mid + 2.2)
    d.arrow(XS[1] - 0.4, t_mid, XS[0] + BW + 0.4, mid - 2.2)


diagram("00-roadmap", draw, w=9.6, h=9.6 * YMAX / 100, xmax=100, ymax=YMAX)
