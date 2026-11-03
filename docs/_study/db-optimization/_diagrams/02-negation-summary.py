"""2장: 부정 조건 정리 (원본 mermaid: NOT IN NULL 포함/미포함, != 조건)."""
from _common import diagram


def node(d, x, y, w, h, title, sub, fc, ec=None):
    d.box(x, y - h / 2, w, h, fc, ec=ec)
    if sub:
        d.text(x + w / 2, y + 1.3, title, size=10.5, weight="bold")
        d.text(x + w / 2, y - 2.0, sub, size=8.8, color=d.P["dim"])
    else:
        d.text(x + w / 2, y, title, size=10.5, weight="bold")


def draw(d):
    P = d.P
    h = 9.0
    # 1행: NULL 포함
    y1 = 40.0
    node(d, 2.0, y1, 28.0, h, "NOT IN 목록에 NULL 포함", "서브쿼리 결과에 NULL이 섞여도 같다", P["gray"])
    d.arrow(30.6, y1, 37.4, y1, color=P["orange"])
    node(d, 38.0, y1, 28.0, h, "항상 0건 반환", "성능이 아니라 결과가 틀린다", P["brown"], ec=P["orange"])
    d.arrow(66.6, y1, 70.4, y1, color=P["accent"])
    node(d, 71.0, y1, 27.0, h, "NOT EXISTS로 바꾼다", "또는 IS NOT NULL 조건 추가", P["green"])

    # 2행: NULL 없음
    y2 = 24.0
    node(d, 2.0, y2, 28.0, h, "NOT IN 목록에 NULL 없음", "결과는 정상", P["gray"])
    d.arrow(30.6, y2, 37.4, y2, color=P["accent"])
    node(d, 38.0, y2, 28.0, h, "인덱스 Range Scan 가능", "걸리는 행이 적을 때 (MySQL)", P["blue"])

    # 3행: != 조건
    y3 = 8.0
    node(d, 2.0, y3, 28.0, h, "!= 조건", "대부분의 행이 걸리기 쉽다", P["gray"])
    d.arrow(30.6, y3, 37.4, y3, color=P["orange"])
    node(d, 38.0, y3, 28.0, h, "Full Scan 가능성 높음", "PostgreSQL은 <>에 인덱스 못 씀", P["brown"])
    d.arrow(66.6, y3, 70.4, y3, color=P["accent"])
    node(d, 71.0, y3, 27.0, h, "IN 변환 또는 인덱스 힌트 검토", "남는 값이 적을 때만 효과", P["purple"])


diagram("02-negation-summary", draw, w=12.5, h=5.0, xmax=100, ymax=48)
