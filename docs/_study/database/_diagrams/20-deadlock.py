"""20장 그림: 데드락. 왼쪽은 두 트랜잭션이 서로의 락을 기다리게 되는 순서(원본 mermaid 시퀀스),
오른쪽은 같은 상황의 대기 그래프(사이클)."""
from matplotlib.patches import Ellipse

from _common import diagram


def draw(d):
    P = d.P
    lanes = [(6, "트랜잭션 T1", P["blue"]), (21, "데이터 A", P["green"]),
             (36, "데이터 B", P["green"]), (51, "트랜잭션 T2", P["blue"])]
    for x, name, fc in lanes:
        d.box(x - 6, 41, 12, 5.5, fc)
        d.text(x, 43.75, name, size=10.5)
        d.ax.plot([x, x], [10.5, 40.8], color=P["edge"], lw=1.1, ls=(0, (4, 3)), zorder=1)

    msgs = [
        (36, 6, 21, "X 락 획득", True),
        (30, 51, 36, "X 락 획득", True),
        (23, 6, 36, "X 락 요청 (T2가 보유 중, 대기)", False),
        (16, 51, 21, "X 락 요청 (T1이 보유 중, 대기)", False),
    ]
    for y, x1, x2, label, ok in msgs:
        color = P["accent"] if ok else P["orange"]
        d.arrow(x1, y, x2 + (-0.4 if x2 > x1 else 0.4), y, color=color, ls="-" if ok else "--")
        d.ax.text((x1 + x2) / 2, y + 1.9, label, fontsize=10, color=color, ha="center",
                  va="center", zorder=6,
                  bbox=dict(facecolor=P["bg"], edgecolor="none", pad=1.2))

    d.box(2, 3, 53, 5.5, P["brown"], ec=P["orange"], lw=1.6)
    d.text(28.5, 5.75, "데드락 발생: 서로 무한 대기", size=11)

    d.ax.plot([60, 60], [3, 47], color=P["edge"], lw=0.8, ls=":")

    # 대기 그래프
    d.text(80, 44, "대기 그래프 (wait-for graph)", size=11.5)
    for cx, name in ((69, "T1"), (91, "T2")):
        # 가로 1단위(0.12인치)와 세로 1단위(5.2/48인치)의 비율을 맞춰 원으로 보이게 한다
        d.ax.add_patch(Ellipse((cx, 25), 10.4, 10.4 * 0.12 / (5.2 / 48), facecolor=P["blue"],
                               edgecolor=P["edge"], lw=1.6, zorder=3))
        d.text(cx, 25, name, size=13)
    d.arrow(72.5, 29.2, 87.5, 29.2, color=P["orange"], rad=-0.35)
    d.text(80, 36.4, "T1은 T2가 쥔 B를 기다림", size=10, color=P["orange"])
    d.arrow(87.5, 20.8, 72.5, 20.8, color=P["orange"], rad=-0.35)
    d.text(80, 13.4, "T2는 T1이 쥔 A를 기다림", size=10, color=P["orange"])
    d.text(80, 6.5, "사이클이 생기면 데드락", size=10.5, color=P["dim"])


diagram("20-deadlock", draw, w=12, h=5.2, xmax=100, ymax=48)
