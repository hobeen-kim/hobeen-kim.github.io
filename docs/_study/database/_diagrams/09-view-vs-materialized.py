"""9장 3절 일반 뷰는 조회할 때마다 계산하고, Materialized View는 결과를 저장해 두었다가 REFRESH 때 다시 계산한다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    # 일반 뷰
    d.text(2, 42.5, "일반 뷰", size=11.5, weight="bold", ha="left", color=P["accent"])
    y = 34
    d.box(2, y - 4, 15, 8, P["chip"])
    d.text(9.5, y, "조회", size=10.5, weight="bold")
    d.box(25, y - 4, 22, 8, P["green"])
    d.text(36, y, "정의된 SELECT 실행", size=10)
    d.box(55, y - 4, 18, 8, P["blue"])
    d.text(64, y, "원래 테이블", size=10)
    d.box(81, y - 4, 17, 8, P["gray"])
    d.text(89.5, y, "최신 결과", size=10)
    d.arrow(17.3, y, 24.7, y, color=P["accent"])
    d.arrow(47.3, y, 54.7, y, color=P["accent"])
    d.arrow(73.3, y, 80.7, y, color=P["accent"])
    d.text(50, 26.8, "조회할 때마다 계산", size=9, color=P["dim"])

    # Materialized View
    d.text(2, 20.5, "Materialized View", size=11.5, weight="bold", ha="left", color=P["accent"])
    y = 12
    d.box(2, y - 4, 15, 8, P["chip"])
    d.text(9.5, y, "REFRESH", size=10.5, weight="bold")
    d.box(25, y - 4, 22, 8, P["green"])
    d.text(36, y, "정의된 SELECT 실행", size=10)
    d.box(55, y - 4, 18, 8, P["purple"], lw=2.0)
    d.text(64, y + 1.4, "저장된 결과", size=10, weight="bold")
    d.text(64, y - 1.8, "(디스크에 보관)", size=8.5, color=P["dim"])
    d.box(81, y - 4, 17, 8, P["chip"])
    d.text(89.5, y, "조회", size=10.5, weight="bold")
    d.arrow(17.3, y, 24.7, y, color=P["orange"])
    d.arrow(47.3, y, 54.7, y, color=P["orange"])
    d.arrow(80.7, y, 73.3, y, color=P["accent"])
    d.text(64, 3.5, "REFRESH 전까지 옛 결과", size=9, color=P["orange"])


diagram("09-view-vs-materialized", draw, w=11, h=4.6, xmax=100, ymax=46)
