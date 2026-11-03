"""9장: 컬럼 추가 안전 순서 (배포 순서와 앱 버전 구간을 함께)."""
from matplotlib.patches import Polygon

from _common import diagram


def draw(d):
    P = d.P
    steps = [
        (2, "1 DDL", "memo TEXT NULL 추가", "blue"),
        (21, "2 배포 v2", "새 행에 memo 쓰기", "purple"),
        (40, "3 백필", "기존 행 청크 UPDATE", "blue"),
        (59, "4 확인", "memo IS NULL 행 0개?", "gray"),
    ]
    for x, head, body, color in steps:
        d.box(x, 28, 15, 12, P[color])
        d.text(x + 7.5, 36.4, head, size=11, weight="bold")
        d.text(x + 7.5, 31.6, body, size=9.3)
    for x in (17, 36, 55):
        d.arrow(x + 0.2, 34, x + 3.8, 34, color=P["accent"], lw=1.8)
    d.arrow(74.2, 34, 77.6, 34, color=P["accent"], lw=1.8)

    # 결정: NOT NULL 필요?
    cx, cy = 84, 34
    d.ax.add_patch(Polygon([(cx - 6.2, cy), (cx, cy + 6), (cx + 6.2, cy), (cx, cy - 6)],
                           closed=True, facecolor=P["chip"], edgecolor=P["edge"], lw=1.4, zorder=3))
    d.text(cx, cy, "NOT NULL\n필요?", size=9.5)
    # 아니오 → 완료
    d.box(93, 30.5, 6, 7, P["green"])
    d.text(96, 34, "완료", size=10, weight="bold")
    d.arrow(90.3, 34, 92.8, 34, color=P["dim"], lw=1.4)
    d.text(90.6, 37.4, "아니오", size=8.5, color=P["dim"])
    # 예 → NOT NULL 추가 → 완료
    d.arrow(cx, cy - 6.1, cx, 23.3, color=P["dim"], lw=1.4)
    d.text(cx + 1.2, 25.6, "예", size=8.5, color=P["dim"], ha="left")
    d.box(76, 15, 16, 8, P["brown"])
    d.text(84, 20.6, "5 DDL", size=10.5, weight="bold")
    d.text(84, 17.2, "NOT NULL (+ 기본값)", size=9)
    d.arrow(92.2, 19, 96, 30.3, color=P["dim"], lw=1.4)

    # 앱 버전 구간 (롤링 배포)
    d.box(2, 8.5, 34, 4, P["chip"], ec=P["orange"])
    d.text(11, 10.5, "앱 v1 (memo를 모른다)", size=9.5, color=P["orange"])
    d.box(21, 3, 53, 4, P["chip"], ec=P["accent"])
    d.text(47.5, 5, "앱 v2 (새 행에 memo를 쓴다)", size=9.5, color=P["accent"])
    d.text(28.5, 20.5, "롤링 배포 중:\nv1과 v2가 함께 돈다", size=9, color=P["dim"])
    d.ax.plot([21, 21], [3, 26.5], color=P["dim"], lw=1.0, ls=":")
    d.ax.plot([36, 36], [3, 26.5], color=P["dim"], lw=1.0, ls=":")

    d.text(11, 15.2, "v1이 넣는 행: memo = NULL", size=9, color=P["orange"])


diagram("09-add-column-steps", draw, w=12, h=5.04, xmax=100, ymax=42)
