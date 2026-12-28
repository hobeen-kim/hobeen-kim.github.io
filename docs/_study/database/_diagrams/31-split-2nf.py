"""31장 2절: 키의 반쪽이 정하던 컬럼을 떼어 낸 세 테이블. sheet_order에는 되풀이가 아직 남아 있다."""
from _common import ROW_H, diagram, table

ORDER = [("20410", "1042", "민지네 농장", "전북", "들판택배"), ("20411", "1043", "초록영농조합", "충남", "산들택배"),
         ("20413", "1041", "언덕농원", "강원", "산들택배"), ("20415", "1043", "초록영농조합", "충남", "산들택배")]
PRODUCT = [("1", "토마토 모종", "모종"), ("2", "고추 모종", "모종"), ("3", "상추 모종", "모종"),
           ("5", "퇴비 20kg", "비료"), ("6", "요소 비료 20kg", "비료")]
ITEM = [("20410", "3", "120", "800"), ("20410", "5", "4", "4500"), ("…", "…", "…", "…"), ("20415", "6", "5", "12000")]


def key(d, x, top, w):
    """기본 키인 컬럼의 머리칸 아래에 굵은 줄을 긋는다."""
    d.ax.plot([x + 0.25, x + w - 0.25], [top - ROW_H] * 2, color=d.P["accent"], lw=3.0, zorder=6, solid_capstyle="butt")


def draw(d):
    P, top, low = d.P, 47.4, 19.8
    table(d, 1, top, "sheet_order", ("order_id", "member_id", "member_name", "region", "courier"), ORDER,
          (9, 10.5, 14, 8, 10), marks={(3, c): "brown" for c in (2, 3, 4)})
    table(d, 65, top, "sheet_product", ("product_id", "product_name", "kind"), PRODUCT, (10.5, 15, 8))
    table(d, 30, low, "sheet_item", ("order_id", "product_id", "qty", "price"), ITEM, (9, 10.5, 7, 8))
    key(d, 1, top, 9)
    key(d, 65, top, 10.5)
    key(d, 30, low, 19.5)

    d.path([(29.6, low - 1.75), (5.5, low - 1.75), (5.5, top - ROW_H * 5 - 0.4)], lw=1.8)
    d.path([(44.25, low + 0.3), (44.25, low + 3.6), (70.25, low + 3.6), (70.25, top - ROW_H * 6 - 0.4)], lw=1.8)
    d.ax.plot([78, 82], [4.0, 4.0], color=P["accent"], lw=3.0, solid_capstyle="butt")
    d.text(83, 4.0, "기본 키", size=9.5, color=P["dim"], ha="left")
    d.arrow(77.6, 7.6, 82.4, 7.6, lw=1.8)
    d.text(83, 7.6, "외래 키", size=9.5, color=P["dim"], ha="left")


diagram("31-split-2nf", draw, w=10, h=5.1, xmax=100, ymax=51)
