"""18장: 장애 뒤 회복 판단 흐름 (옛 글의 mermaid flowchart를 옮긴 그림)."""
from matplotlib.patches import Polygon

from _common import diagram


def draw(d):
    P = d.P
    y, h = 22.0, 11.0
    yc = y + h / 2
    # 시작
    d.box(0.8, y, 13.0, h, P["purple"], lw=1.5, r=0.22)
    d.text(7.3, yc, "장애 발생 후\n복구 시작", size=10.5)
    d.box(17.0, y, 14.5, h, P["blue"], lw=1.5)
    d.text(24.25, yc, "가장 최근\n체크포인트 식별", size=10.5)
    d.box(34.7, y, 14.5, h, P["blue"], lw=1.5)
    d.text(41.95, yc, "체크포인트 이후\n로그 스캔", size=10.5)
    # 판단(마름모)
    cx, hw, hh = 60.5, 8.6, 10.0
    d.ax.add_patch(Polygon([(cx - hw, yc), (cx, yc + hh), (cx + hw, yc), (cx, yc - hh)],
                           closed=True, facecolor=P["brown"], edgecolor=P["edge"], lw=1.5, zorder=2))
    d.text(cx, yc, "트랜잭션이\nCOMMIT\n완료?", size=10)
    # REDO / UNDO
    d.box(73.0, 39.0, 15.0, 11.0, P["green"], ec=P["accent"], lw=2.0)
    d.text(80.5, 44.5, "REDO\n(커밋 결과 재적용)", size=10.5)
    d.box(73.0, 5.0, 15.0, 11.0, P["brown"], ec=P["orange"], lw=2.0)
    d.text(80.5, 10.5, "UNDO\n(미완료 변경 롤백)", size=10.5)
    # 완료
    d.box(90.5, y, 9.0, h, P["purple"], lw=1.5, r=0.22)
    d.text(95.0, yc, "복구\n완료", size=10.5)
    # 화살표
    d.arrow(13.9, yc, 16.9, yc, color=P["edge"])
    d.arrow(31.6, yc, 34.6, yc, color=P["edge"])
    d.arrow(49.3, yc, cx - hw - 0.1, yc, color=P["edge"])
    d.arrow(cx, yc + hh + 0.2, 72.8, 44.5, color=P["accent"], rad=-0.3)
    d.arrow(cx, yc - hh - 0.2, 72.8, 10.5, color=P["orange"], rad=0.3)
    d.text(57.6, 41.5, "예", size=10.5, color=P["accent"], weight="bold")
    d.text(56.0, 13.0, "아니오", size=10.5, color=P["orange"], weight="bold")
    d.arrow(88.2, 44.5, 95.0, y + h + 0.2, color=P["edge"], rad=-0.25)
    d.arrow(88.2, 10.5, 95.0, y - 0.2, color=P["edge"], rad=0.25)


diagram("18-recovery-flow", draw, w=12, h=5.0, xmax=100, ymax=55)
