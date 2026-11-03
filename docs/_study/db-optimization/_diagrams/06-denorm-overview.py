"""CH6 1절 반정규화 세 기법 한눈에 보기: 원본에서 사본으로, 그리고 그 대가 (light/dark PNG)."""
from _common import diagram


def chips(d, x, y_top, w, labels, h=2.6, gap=0.6, color=None):
    P = d.P
    for i, s in enumerate(labels):
        y = y_top - (i + 1) * (h + gap)
        d.box(x, y, w, h, P["chip"], lw=0.9)
        d.text(x + w / 2, y + h / 2, s, size=8.2, color=color)


def column(d, x, title, src_title, src_rows, method, dst_title, dst_rows, cost):
    P = d.P
    w = 30
    d.text(x + w / 2, 45, title, size=10.4, weight="bold")
    d.box(x, 24.5, w, 18, P["blue"], lw=1.2)
    d.text(x + w / 2, 40.6, src_title, size=9)
    chips(d, x + 2, 39, w - 4, src_rows)
    d.arrow(x + w / 2, 24.3, x + w / 2, 19.6)
    d.text(x + w / 2 + 1.2, 22, method, size=8.4, color=P["accent"], ha="left")
    d.box(x, 9, w, 10.4, P["green"], lw=1.2)
    d.text(x + w / 2, 17.1, dst_title, size=9)
    chips(d, x + 2, 15.6, w - 4, dst_rows)
    d.box(x, 1.5, w, 5, P["chip"], ec=P["orange"], lw=1.3)
    d.text(x + w / 2, 4, cost, size=8.6, color=P["orange"])


def draw(d):
    column(d, 1, "요약 테이블",
           "orders (주문 1건 = 1행)",
           ["11-02 09:10  32,000", "11-02 13:45  8,000", "11-02 22:30  21,000", "..."],
           "배치로 묶어서 UPSERT",
           "daily_order_stats (하루 = 1행)",
           ["2026-11-02  3건  61,000"],
           "대가: 배치 주기만큼 늦은 값")
    column(d, 35, "카운터 캐시",
           "comments (댓글 1건 = 1행)",
           ["post 42: 좋은 글이네요", "post 42: 질문 있습니다", "post 42: 감사합니다", "..."],
           "쓸 때마다 +1, -1",
           "posts.comment_count",
           ["id 42  comment_count = 3"],
           "대가: 쓰기마다 갱신, 동시성 주의")
    column(d, 69, "JSON 컬럼",
           "product_attributes (속성 1개 = 1행)",
           ["1  color  white", "1  material  cotton", "1  sizes  S,M,L", "..."],
           "한 컬럼에 모아 저장",
           "products.attributes (JSONB)",
           ['{"color": "white", ...}'],
           "대가: FK, 타입 검사가 약해짐")


diagram("06-denorm-overview", draw, w=13, h=6.2, xmax=100, ymax=47.5)
