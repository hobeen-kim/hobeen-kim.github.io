"""9장 5절 트리거 실행 흐름: BEFORE 트리거, 실제 변경, AFTER 트리거가 한 트랜잭션 안에서 차례로 돈다(옛 mermaid) (light/dark PNG)."""
from matplotlib.patches import Polygon

from _common import diagram


def diamond(d, cx, cy, w, h, label):
    P = d.P
    d.ax.add_patch(Polygon([(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)],
                           closed=True, facecolor=P["gray"], edgecolor=P["edge"], lw=1.4, zorder=2))
    d.text(cx, cy, label, size=9.2)


def draw(d):
    P = d.P
    ax = d.ax
    y = 21

    # 트랜잭션 테두리
    d.box(20, 2, 79, 45, P["bg"], ec=P["accent"], lw=1.4)
    d.text(59.5, 44.6, "하나의 트랜잭션", size=9.5, color=P["accent"])

    d.box(1, y - 6, 16, 12, P["chip"])
    d.text(9, y + 2, "UPDATE employees", size=8.8, weight="bold")
    d.text(9, y - 2, "SET salary = ...", size=8.8, color=P["dim"])

    diamond(d, 30, y, 16, 14, "BEFORE UPDATE\n트리거 있음?")
    d.box(22.5, 32.5, 15, 9, P["brown"])
    d.text(30, 38.6, "BEFORE 트리거", size=9.5, weight="bold")
    d.text(30, 35.0, "검증, 값 변환", size=8.5, color=P["dim"])

    d.box(44, y - 5, 15, 10, P["blue"], lw=2.0)
    d.text(51.5, y + 1.6, "실제 UPDATE", size=9.8, weight="bold")
    d.text(51.5, y - 2.0, "행 변경", size=8.5, color=P["dim"])

    diamond(d, 69, y, 16, 14, "AFTER UPDATE\n트리거 있음?")
    d.box(61.5, 32.5, 15, 9, P["brown"])
    d.text(69, 38.6, "AFTER 트리거", size=9.5, weight="bold")
    d.text(69, 35.0, "감사 로그 기록", size=8.5, color=P["dim"])

    d.box(84, y - 5, 13, 10, P["green"])
    d.text(90.5, y, "완료", size=10.5, weight="bold")

    # 화살표
    d.arrow(17.3, y, 21.8, y, color=P["accent"])
    d.arrow(30, y + 7.2, 30, 32.2, color=P["accent"])           # 예 → BEFORE
    d.text(31.4, 30.0, "예", size=8.5, color=P["accent"], ha="left")
    d.arrow(37.7, 35, 47, y + 5.3, color=P["accent"])           # BEFORE → UPDATE
    ax.plot([30, 30], [y - 7.2, 7], color=P["edge"], lw=1.3, zorder=3)   # 아니오
    d.text(31.4, 10.5, "아니오", size=8.5, color=P["dim"], ha="left")
    d.arrow(30, 7, 51.5, y - 5.3, color=P["edge"], lw=1.3, rad=0.3)
    d.arrow(59.3, y, 60.8, y, color=P["accent"])
    d.arrow(69, y + 7.2, 69, 32.2, color=P["accent"])           # 예 → AFTER
    d.text(70.4, 30.0, "예", size=8.5, color=P["accent"], ha="left")
    d.arrow(76.7, 35, 86, y + 5.3, color=P["accent"])           # AFTER → 완료
    d.arrow(77.2, y, 83.7, y, color=P["edge"], lw=1.3)          # 아니오 → 완료
    d.text(80.4, y - 2.2, "아니오", size=8.5, color=P["dim"])


diagram("09-trigger-flow", draw, w=12, h=5.4, xmax=100, ymax=49)
