"""31장 3절: 다섯 규칙이 저마다 테이블 하나가 된 모습."""
from _common import ROW_H, diagram, table

ORDER = [("20410", "1042"), ("20411", "1043"), ("20413", "1041"), ("20415", "1043")]
MEMBER = [("1041", "언덕농원", "강원"), ("1042", "민지네 농장", "전북"), ("1043", "초록영농조합", "충남")]
REGION = [("강원", "산들택배"), ("전북", "들판택배"), ("충남", "산들택배")]
PRODUCT = [("1", "토마토 모종", "모종"), ("2", "고추 모종", "모종"), ("3", "상추 모종", "모종"),
           ("5", "퇴비 20kg", "비료"), ("6", "요소 비료 20kg", "비료")]
ITEM = [("20410", "3", "120", "800"), ("20410", "5", "4", "4500"), ("…", "…", "…", "…"), ("20415", "6", "5", "12000")]


def key(d, x, top, w):
    """기본 키인 컬럼의 머리칸 아래에 굵은 줄을 긋는다."""
    d.ax.plot([x + 0.25, x + w - 0.25], [top - ROW_H] * 2, color=d.P["accent"], lw=3.0, zorder=6, solid_capstyle="butt")


def draw(d):
    P, top, low, mid = d.P, 48.6, 26.2, ROW_H / 2
    table(d, 1, top, "sheet_order", ("order_id", "member_id"), ORDER, (9, 10.5))
    table(d, 34, top, "sheet_member", ("member_id", "member_name", "region"), MEMBER, (10.5, 14, 8))
    table(d, 80, top, "sheet_region", ("region", "courier"), REGION, (8, 10))
    table(d, 1, low, None, ("order_id", "product_id", "qty", "price"), ITEM, (9, 10.5, 7, 8))
    d.text(9, low + 1.4, "sheet_item", size=10.5, ha="left")
    table(d, 48, low, "sheet_product", ("product_id", "product_name", "kind"), PRODUCT, (10.5, 15, 8))
    for x, y, w in ((1, top, 9), (34, top, 10.5), (80, top, 8), (1, low, 19.5), (48, low, 10.5)):
        key(d, x, y, w)

    d.arrow(20.8, top - mid, 33.7, top - mid)
    d.arrow(66.8, top - mid, 79.7, top - mid)
    d.arrow(5.5, low + 0.2, 5.5, top - ROW_H * 5 - 0.2)
    d.path([(15.25, low - ROW_H * 5 - 0.3), (15.25, 1.6), (53.25, 1.6), (53.25, low - ROW_H * 6 - 0.3)])
    d.ax.plot([87, 91], [6.2, 6.2], color=P["accent"], lw=3.0, solid_capstyle="butt")
    d.text(92, 6.2, "기본 키", size=9.5, color=P["dim"], ha="left")
    d.arrow(86.6, 9.8, 91.4, 9.8, lw=1.8)
    d.text(92, 9.8, "외래 키", size=9.5, color=P["dim"], ha="left")


diagram("31-split-3nf", draw, w=10, h=5.2, xmax=100, ymax=52)
