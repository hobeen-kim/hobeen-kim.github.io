"""31장 4절: 상담사가 작물을 정하는 종속을 assignment에서 떼어 내기 전과 뒤."""
from _common import ROW_H, diagram, table

BEFORE = [("1042", "1 토마토", "3 준호"), ("1042", "4 딸기", "8 민서"), ("1043", "1 토마토", "3 준호"),
          ("1044", "4 딸기", "8 민서"), ("1046", "2 고추", "5 도윤")]
PAIRS = [("1042", "3 준호"), ("1042", "8 민서"), ("1043", "3 준호"), ("1044", "8 민서"), ("1046", "5 도윤")]
ADVISOR = [("3 준호", "1 토마토"), ("5 도윤", "2 고추"), ("8 민서", "4 딸기")]


def key(d, x, top, w):
    """기본 키인 컬럼의 머리칸 아래에 굵은 줄을 긋는다."""
    d.ax.plot([x + 0.25, x + w - 0.25], [top - ROW_H] * 2, color=d.P["accent"], lw=3.0, zorder=6, solid_capstyle="butt")


def decide(d, x1, x2, top, color):
    """정하는 컬럼에서 정해지는 컬럼으로 머리칸 위를 넘어가는 화살표."""
    d.path([(x1, top + 0.2), (x1, top + 2.8), (x2, top + 2.8), (x2, top + 0.2)], color=d.P[color], lw=1.8)
    d.text((x1 + x2) / 2, top + 4.2, "정한다", size=9.5, color=d.P[color])


def draw(d):
    P, top, mid = d.P, 22.4, ROW_H / 2
    table(d, 1, top, None, ("member_id", "crop_id", "staff_id"), BEFORE, (10.5, 10, 9.5),
          marks={(2, 1): "brown", (3, 1): "brown"})
    d.text(1, top + 7.0, "assignment", size=10.5, ha="left")
    key(d, 1, top, 20.5)
    decide(d, 26.25, 16.5, top, "orange")

    y = top - ROW_H * 3.5
    d.arrow(33.5, y, 42.5, y, color=P["edge"], lw=1.8)
    d.text(38, y + 2.0, "나눈다", size=9.5, color=P["dim"])

    table(d, 45.5, top, None, ("member_id", "staff_id"), PAIRS, (10.5, 9.5))
    d.text(45.5, top + 7.0, "member_advisor", size=10.5, ha="left")
    key(d, 45.5, top, 20)
    table(d, 79, top, None, ("staff_id", "crop_id"), ADVISOR, (9.5, 10))
    d.text(79, top + 7.0, "advisor", size=10.5, ha="left")
    key(d, 79, top, 9.5)
    d.arrow(65.8, top - mid, 78.7, top - mid)
    d.text(72.2, top - mid + 1.6, "외래 키", size=9.5, color=P["dim"])
    decide(d, 83.75, 93.5, top, "violet")


diagram("31-bcnf", draw, w=10, h=3.15, xmax=100, ymax=31.5)
