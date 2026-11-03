"""CH5 6절 오래된 데이터 지우기: 행 단위 DELETE와 파티션 단위 DROP/DETACH 비교 (light/dark PNG)."""
from _common import diagram, FancyBboxPatch


def draw(d):
    P = d.P
    # 왼쪽: DELETE
    x0 = 1
    d.text(x0, 48.3, "DELETE ... WHERE created_at < '2024-01-01'", size=10.2, weight="bold", ha="left")
    d.box(x0, 12, 22, 31, P["brown"], lw=1.2)
    d.text(x0 + 11, 40.6, "orders_2023 (30만 행)", size=9)
    for i in range(7):
        y = 35 - i * 3.3
        d.box(x0 + 2, y, 18, 2.5, P["chip"], lw=0.9)
        d.arrow(x0 + 27, 38.5 - i * 0.2, x0 + 20.3, y + 1.25, color=P["orange"], lw=1.1)
    d.text(x0 + 11, 13.8, "...", size=10, color=P["dim"])
    d.box(x0 + 27.5, 33.5, 17, 9.5, P["chip"], ec=P["orange"], lw=1.4)
    d.text(x0 + 36, 38.25, "행마다\n삭제 표시, 인덱스 정리,\n로그(WAL, 언두) 기록", size=8.6, color=P["orange"])
    d.text(x0 + 36, 25, "행 수만큼\n일이 늘어난다", size=9.2, color=P["orange"], weight="bold")
    d.box(x0, 3, 44, 5.5, P["chip"], lw=1.2)
    d.text(x0 + 22, 5.75, "끝난 뒤에도 파일 크기 그대로 (17MB)", size=9)

    d.ax.plot([49, 49], [1, 49], color=P["edge"], lw=0.8, zorder=1)

    # 오른쪽: DETACH / DROP PARTITION
    x1 = 51
    d.text(x1, 48.3, "DETACH / DROP PARTITION", size=10.2, weight="bold", ha="left")
    d.box(x1, 12, 25, 31, P["blue"], lw=1.2)
    d.text(x1 + 12.5, 40.6, "orders (파티션 테이블)", size=9)
    d.ax.add_patch(FancyBboxPatch(
        (x1 + 2.5, 26), 20, 10, boxstyle="round,pad=0.02,rounding_size=0.6",
        linewidth=1.4, edgecolor=P["orange"], facecolor=P["bg"], linestyle="--"))
    d.text(x1 + 12.5, 31, "떼어 낸 자리", size=8.8, color=P["dim"])
    d.box(x1 + 2.5, 14.5, 20, 9, P["green"], lw=1.2)
    d.text(x1 + 12.5, 19, "orders_2024", size=9)
    d.arrow(x1 + 23, 31, x1 + 30.8, 31, color=P["orange"])
    d.text(x1 + 26.9, 33, "떼어 냄", size=8.6, color=P["orange"])
    d.box(x1 + 31, 26, 17, 10, P["brown"], lw=1.2)
    d.text(x1 + 39.5, 31, "orders_2023\n(30만 행 통째로)", size=8.8)
    d.text(x1 + 39.5, 19.5, "DETACH: 독립 테이블로 남김\nDROP: 파일째 삭제,\n공간 즉시 반환", size=8.6, color=P["dim"])
    d.box(x1, 3, 47, 5.5, P["chip"], ec=P["accent"], lw=1.4)
    d.text(x1 + 23.5, 5.75, "행을 하나씩 건드리지 않는다: 메타데이터만 바꾼다", size=9, color=P["accent"])


diagram("05-delete-vs-drop", draw, w=13, h=6.5, xmax=100, ymax=50)
