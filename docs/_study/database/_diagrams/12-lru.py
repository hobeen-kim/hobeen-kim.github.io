"""12장 (심화): InnoDB 버퍼 풀 LRU 리스트의 young 구역과 old 구역 (중간 삽입)."""
from _common import diagram


def draw(d):
    P = d.P
    x0, x1 = 6, 114
    mid = x0 + (x1 - x0) * 5 / 8
    y0, h = 14, 10
    # 두 구역
    d.box(x0, y0, mid - x0, h, P["green"])
    d.box(mid, y0, x1 - mid, h, P["brown"])
    d.text((x0 + mid) / 2, y0 + h + 3, "young 구역: 최근에 다시 쓴 페이지 (약 5/8)", size=9.8,
           weight="bold")
    d.text((mid + x1) / 2, y0 + h + 3, "old 구역 (약 3/8)", size=9.8, weight="bold")
    # 페이지 칩
    for i in range(8):
        x = x0 + 2 + i * 8.3
        d.box(x, y0 + 2.5, 6, 5, P["chip"], lw=0.8)
    for i in range(5):
        x = mid + 2 + i * 7.9
        d.box(x, y0 + 2.5, 6, 5, P["chip"], lw=0.8)
    # 머리, 꼬리
    d.text(x0, y0 - 3, "머리(head)", size=9, color=P["dim"], ha="left")
    d.text(x1, y0 - 3, "꼬리(tail)", size=9, color=P["dim"], ha="right")
    # 새 페이지는 중간으로
    d.arrow(mid, 40, mid + 0.8, y0 + h + 0.3, color=P["accent"], lw=2)
    d.text(mid + 2, 41.5, "새로 읽은 페이지는 중간(old 구역 머리)에 넣는다", size=9.3,
           color=P["accent"], weight="bold", ha="left")
    # old에서 다시 쓰이면 young 머리로
    d.arrow(mid + 12, y0 - 0.5, x0 + 4, y0 - 0.5, color=P["violet"], lw=1.8, rad=-0.18)
    d.text(46, 3, "old 구역에서 다시 쓰이면 young 머리로 옮긴다 (첫 접근 뒤 1초가 지나야 함)",
           size=9, color=P["violet"], weight="bold")
    # 꼬리에서 내보내기
    d.arrow(x1 + 0.3, y0 + h / 2, x1 + 5.5, y0 + h / 2, color=P["orange"], lw=2.2)
    d.text(x1, y0 - 6.3, "여기서 내보낸다", size=9, color=P["orange"], weight="bold", ha="right")

diagram("12-lru", draw, w=12, h=4.6, xmax=120, ymax=46)
