"""CH6 4절 동적 속성 저장: EAV 행 구조와 JSONB 컬럼 비교 (light/dark PNG)."""
from _common import diagram

H = 3.6


def table(d, x, y_top, cols, rows, size=8.4):
    """cols: [(이름, 너비)], rows: [[값...]]. 반환: 표 아래 y."""
    P = d.P
    cx = x
    for name, w in cols:
        d.box(cx, y_top - H, w, H, P["gray"], lw=1.0)
        d.text(cx + w / 2, y_top - H / 2, name, size=8.8, weight="bold")
        cx += w
    for i, vals in enumerate(rows):
        y = y_top - H * (i + 2)
        cx = x
        for (name, w), v in zip(cols, vals):
            d.box(cx, y, w, H, P["chip"], lw=1.0)
            d.text(cx + w / 2, y + H / 2, v, size=size)
            cx += w
    return y_top - H * (len(rows) + 1)


def draw(d):
    P = d.P
    # 왼쪽: EAV
    x0 = 1
    d.text(x0, 48.5, "EAV: 속성 하나 = 행 하나", size=10.2, weight="bold", ha="left")
    yb = table(d, x0, 45, [("product_id", 11), ("attribute_name", 15), ("attribute_value", 16)],
               [["1", "color", "white"], ["1", "material", "cotton"], ["1", "sizes", "S,M,L"],
                ["2", "battery", "5000mAh"], ["2", "storage", "256GB"], ["2", "os", "Android"]])
    d.box(x0, yb - 12.5, 42, 9, P["chip"], ec=P["orange"], lw=1.3)
    d.text(x0 + 21, yb - 8,
           "흰색 면 상품 찾기:\n같은 테이블을 두 번 조인\n값은 모두 문자열", size=8.8, color=P["orange"])

    d.ax.plot([47, 47], [6, 50], color=P["edge"], lw=0.8, zorder=1)

    # 오른쪽: JSONB
    x1 = 49
    d.text(x1, 48.5, "JSONB: 속성을 한 컬럼에", size=10.2, weight="bold", ha="left")
    yb2 = table(d, x1, 45, [("id", 5), ("name", 10), ("attributes (JSONB)", 35)],
                [["1", "반팔티", '{"color": "white", "sizes": [...], "material": "cotton"}'],
                 ["2", "스마트폰", '{"battery": "5000mAh", "storage": "256GB", "os": ...}']],
                size=7.8)
    d.box(x1, yb2 - 12.5, 50, 9, P["chip"], ec=P["accent"], lw=1.3)
    d.text(x1 + 25, yb2 - 8,
           "흰색 면 상품 찾기:\nattributes @> '{\"color\": \"white\", \"material\": \"cotton\"}'\nGIN 인덱스로 빠르게",
           size=8.8, color=P["accent"])


diagram("06-eav-vs-jsonb", draw, w=13, h=5.6, xmax=100, ymax=51)
