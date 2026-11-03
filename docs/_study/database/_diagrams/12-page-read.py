"""12장: 행 하나가 필요해도 그 행이 든 페이지를 통째로 읽는다."""
from _common import diagram


def page(d, x, y, title, rows, fc, hl=False, hl_row=None):
    P = d.P
    d.box(x, y, 12, 27, fc, ec=P["accent"] if hl else P["edge"], lw=2.2 if hl else 1.2)
    d.text(x + 6, y + 24.3, title, size=9.5, weight="bold")
    for i in range(7):
        ry = y + 19.5 - i * 2.75
        is_hl = hl_row is not None and i == hl_row
        d.box(x + 1.2, ry, 9.6, 1.9, P["orange"] if is_hl else P["chip"],
              ec=P["edge"], lw=0.6, r=0.005)
    d.text(x + 6, y + 1.8, rows, size=8.3, color=P["dim"])


def draw(d):
    P = d.P
    # 디스크 쪽
    d.box(2, 0.6, 63, 36, P["brown"], alpha=0.55)
    d.text(33.5, 3, "디스크: users 테이블의 데이터 파일", size=10.5, weight="bold")
    page(d, 5, 6, "페이지 1", "id 1~234", P["brown"])
    page(d, 19, 6, "페이지 2", "id 235~468", P["brown"], hl=True)
    page(d, 33, 6, "페이지 3", "id 469~702", P["brown"])
    d.text(49, 19.5, "…", size=16, color=P["dim"])
    page(d, 51, 6, "페이지 1,280", "", P["brown"])

    # 메모리 쪽
    d.box(86, 0.6, 32, 36, P["blue"], alpha=0.75)
    d.text(102, 3, "메모리: 버퍼 풀", size=10.5, weight="bold")
    page(d, 96, 6, "페이지 2", "id 235~468", P["blue"], hl=True, hl_row=2)
    d.text(110.5, 21.5, "id = 300", size=8.5, color=P["orange"], weight="bold", ha="left")

    # 페이지 통째로 옮기기
    d.arrow(25, 33.2, 102, 33.2, color=P["accent"], rad=-0.22, lw=2.2)
    d.text(66, 46.5, "페이지 2를 통째로 읽는다 (16KB, I/O 1번)", size=10, color=P["accent"],
           weight="bold")
    # 요청
    d.box(68, 12, 16, 9, P["chip"])
    d.text(76, 18.3, "필요한 것:", size=8.5, color=P["dim"])
    d.text(76, 14.8, "id = 300 행", size=9.5, weight="bold")


diagram("12-page-read", draw, w=12, h=5.2, xmax=120, ymax=52)
