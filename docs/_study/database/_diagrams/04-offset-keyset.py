"""4장: OFFSET 방식은 앞 행을 모두 읽고 버리고, 키셋 방식은 인덱스로 바로 찾아가는 차이."""
from _common import diagram


def draw(d):
    P = d.P
    x0, x1, xr = 22, 88, 92   # 막대 시작, 버리는 구간 끝, 막대 끝
    # OFFSET 방식
    d.text(11, 33.5, "OFFSET 방식", size=10.5, weight="bold")
    d.text(11, 29.6, "LIMIT 10\nOFFSET 199990", size=8.4, color=P["dim"])
    d.box(x0, 30, x1 - x0, 6, P["gray"], lw=1.0)
    d.text((x0 + x1) / 2, 33, "199,990행을 읽고 버린다", size=9.6)
    d.box(x1, 30, xr - x1, 6, P["green"], lw=1.0)
    d.arrow(x0, 38.6, x1, 38.6, lw=1.4, color=P["orange"])
    d.text((x0 + x1) / 2, 41, "처음부터 하나씩 센다", size=8.8, color=P["orange"])
    d.text(xr, 26.6, "읽은 행 200,000", size=9, color=P["dim"], ha="right")

    # 키셋 방식
    d.text(11, 12.5, "키셋 방식", size=10.5, weight="bold")
    d.text(11, 8.6, "WHERE id > 199990\nLIMIT 10", size=8.4, color=P["dim"])
    d.box(x0, 9, x1 - x0, 6, P["chip"], lw=1.0)
    d.text((x0 + x1) / 2, 12, "읽지 않는다", size=9.6, color=P["dim"])
    d.box(x1, 9, xr - x1, 6, P["green"], lw=1.0)
    d.arrow(x0 + 2, 16.2, x1 + 1.2, 15.4, lw=1.6, rad=-0.1)
    d.text(55, 23.6, "인덱스로 id 199991 위치를 바로 찾는다", size=8.8, color=P["accent"])
    d.text(xr, 5.6, "읽은 행 10", size=9, color=P["dim"], ha="right")

    # 눈금
    for y in (28.2, 7.2):
        d.text(x0, y, "id 1", size=8, color=P["dim"], ha="left")
    d.text(xr - 0.5, 37.6, "10행 반환", size=8, color=P["accent"], ha="right")


diagram("04-offset-keyset", draw, w=12, h=5.4, xmax=100, ymax=45)
