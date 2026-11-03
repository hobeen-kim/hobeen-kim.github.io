"""CH5 6절 주문 이력 파티션 아카이빙 흐름: 월별 파티션, 보존 기간 경과, 콜드 스토리지 또는 DROP (light/dark PNG)."""
from _common import diagram


def node(d, x, y, w, h, s, fc, size=9.4, ec=None, color=None):
    d.box(x, y, w, h, fc, ec=ec)
    d.text(x + w / 2, y + h / 2, s, size=size, color=color)


def draw(d):
    P = d.P
    # orders 와 월별 파티션
    node(d, 1, 11, 14, 8, "orders 테이블", P["blue"], size=10)
    parts = [("orders_2024_01", 27), ("orders_2024_02", 15), ("...", 3)]
    for name, y in parts:
        d.arrow(15.2, 15, 23.8, y + 2.5, color=P["accent"], lw=1.4)
        if name == "...":
            d.text(31, y + 2.5, "...", size=11, color=P["dim"])
        else:
            node(d, 24, y, 15, 5, name, P["chip"], size=9)
    d.text(8, 22.5, "월별 파티션으로 나눔", size=8.6, color=P["dim"])

    # 5년 경과 -> 결정
    d.arrow(39.2, 29.5, 49.8, 29.5, color=P["orange"])
    d.text(44.5, 31.6, "5년 경과", size=8.8, color=P["orange"])
    node(d, 50, 25.5, 15, 8, "아카이빙 결정", P["purple"], size=10)

    # 콜드 스토리지 갈래
    d.ax.plot([57.5, 57.5], [33.7, 37], color=P["accent"], lw=1.8, zorder=4)
    d.arrow(57.4, 37, 68.8, 37, color=P["accent"])
    d.text(59, 35.2, "콜드 스토리지 필요", size=8.6, color=P["accent"], ha="left")
    node(d, 69, 33, 14, 8, "S3에\nParquet로 저장", P["green"], size=9.2)
    d.arrow(83.2, 37, 86.3, 37, color=P["accent"])
    node(d, 86.5, 33, 12.5, 8, "Athena로\n필요 시 조회", P["green"], size=9.2)

    # 법적 삭제 갈래
    d.ax.plot([57.5, 57.5], [25.3, 16], color=P["orange"], lw=1.8, zorder=4)
    d.arrow(57.4, 16, 68.8, 16, color=P["orange"])
    d.text(59, 18, "법적으로 삭제 가능", size=8.6, color=P["orange"], ha="left")
    node(d, 69, 10.5, 30, 11, "DROP TABLE orders_2024_01\n공간 즉시 반환", P["brown"], size=9.4)


diagram("05-partition-archiving", draw, w=13, h=3.6, xmax=100, ymax=42)
