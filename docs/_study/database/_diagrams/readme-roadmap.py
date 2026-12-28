"""소개 페이지의 학습 로드맵: 68장을 아홉 부로 (light/dark PNG)."""
from _common import diagram

BW, TITLE_H, PITCH, PAD = 22.6, 7.4, 3.0, 1.2
XS = [1.0, 26.1, 51.2, 76.3]

PARTS = {
    "why": ("왜 쓰나", "1~4장", "gray", ["엑셀이 어긋난 까닭", "설치와 첫 쿼리", "종류와 스키마"]),
    "table": ("테이블 만들기", "5~10장", "blue", ["관계형 모델과 키", "알맞은 타입", "제약 조건"]),
    "sql": ("SQL로 묻고 고치기", "11~27장", "blue", ["조회와 NULL", "집계와 JOIN", "서브쿼리와 CTE", "윈도우 함수", "뷰와 관계 대수"]),
    "design": ("설계하기", "28~32장", "blue", ["요구에서 ERD까지", "ERD를 테이블로", "정규화"]),
    "store": ("저장 구조와 인덱스", "33~39장", "green", ["페이지와 버퍼 풀", "B+트리 인덱스", "인덱스 고르기", "벡터 검색"]),
    "run": ("쿼리 실행", "40~44장", "brown", ["EXPLAIN 읽기", "JOIN 알고리즘", "느린 쿼리 고치기"]),
    "tx": ("트랜잭션과 동시성", "45~53장", "purple", ["격리 수준과 MVCC", "락과 데드락", "마지막 남은 재고"]),
    "ops": ("운영하고 키우기", "54~67장", "chip", ["커넥션 풀과 복제", "백업과 되살리기", "권한과 암호화", "샤딩과 분산", "분석용 저장소"]),
    "all": ("종합", "68장", "gray", ["가게를 처음부터", "다시 설계하기"]),
}


def box_h(key):
    return TITLE_H + len(PARTS[key][3]) * PITCH + PAD


FORK = 3.2                                     # 6부와 7부 사이의 틈
ROW1 = box_h("sql")
ROW2 = max(box_h("run") + box_h("tx") + FORK, box_h("ops"))
LABEL, GAP = 4.0, 6.0
YMAX = 0.8 + ROW2 + GAP + ROW1 + LABEL + 0.6


def group(d, key, x, mid):
    title, chapters, color, lines = PARTS[key]
    P, h = d.P, box_h(key)
    top = mid + h / 2
    d.box(x, top - h, BW, h, P[color])
    d.text(x + BW / 2, top - 2.3, title, size=12.5, weight="bold")
    d.text(x + BW / 2, top - 5.1, chapters, size=10.5, color=P["accent"])
    for i, s in enumerate(lines):
        d.text(x + BW / 2, top - TITLE_H - PITCH * (i + 0.5), s, size=10.8)
    return top - h, top


def draw(d):
    P = d.P
    m2 = 0.8 + ROW2 / 2
    m1 = 0.8 + ROW2 + GAP + ROW1 / 2
    d.text(XS[0], m1 + ROW1 / 2 + LABEL / 2 + 0.4, "주문이 열셋인 가게", size=11.5, color=P["dim"], ha="left")
    for k, x in zip(("why", "table", "sql", "design"), XS):
        bottom, _ = group(d, k, x, m1)
    for a, b in zip(XS, XS[1:]):
        d.arrow(a + BW + 0.2, m1, b - 0.2, m1)
    _, store_top = group(d, "store", XS[3], m2)
    d.arrow(XS[3] + BW / 2, bottom - 0.4, XS[3] + BW / 2, store_top + 0.4)
    d.text(XS[0], m2 + ROW2 / 2 - 1.2, "주문이 백만 건으로 자란 가게", size=11.5, color=P["dim"], ha="left")
    run_mid = m2 + (box_h("tx") + FORK) / 2
    tx_mid = m2 - (box_h("run") + FORK) / 2
    group(d, "run", XS[2], run_mid)
    group(d, "tx", XS[2], tx_mid)
    group(d, "ops", XS[1], m2)
    group(d, "all", XS[0], m2)
    for mid in (run_mid, tx_mid):
        off = (mid - m2) * 0.35
        d.arrow(XS[3] - 0.2, m2 + off, XS[2] + BW + 0.2, mid - (mid - m2) * 0.35)
        d.arrow(XS[2] - 0.2, mid - (mid - m2) * 0.35, XS[1] + BW + 0.2, m2 + off)
    d.arrow(XS[1] - 0.2, m2, XS[0] + BW + 0.2, m2)


diagram("readme-roadmap", draw, w=9.8, h=YMAX * 0.128, ymax=YMAX)
