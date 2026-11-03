"""21장 그림: 동시성 제어 전략 선택 흐름. 원본 mermaid flowchart를 옮겼다."""
from matplotlib.patches import Polygon

from _common import diagram


def diamond(d, cx, cy, w, h, text):
    P = d.P
    d.ax.add_patch(Polygon([(cx - w / 2, cy), (cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2)],
                           closed=True, facecolor=P["purple"], edgecolor=P["edge"], lw=1.4,
                           zorder=3))
    d.text(cx, cy, text, size=10.5)


def node(d, cx, cy, w, h, text, fc, ec=None, lw=1.4):
    d.box(cx - w / 2, cy - h / 2, w, h, fc, ec=ec, lw=lw)
    d.text(cx, cy, text, size=10.5)


def tag(d, x, y, s, ha="center"):
    d.text(x, y, s, size=10, color=d.P["orange"], ha=ha)


def draw(d):
    P = d.P
    node(d, 50, 48.5, 26, 4.6, "동시성 제어 전략 선택", P["gray"])
    diamond(d, 50, 39.0, 26, 9, "충돌 발생 빈도는?")
    diamond(d, 50, 26.5, 24, 9, "분산 환경인가?")
    diamond(d, 50, 14.0, 30, 10, "Redis 등\n분산 락 인프라가 있는가?")
    node(d, 15, 26.5, 25, 7, "비관적 락\n(SELECT ... FOR UPDATE)", P["brown"])
    node(d, 86, 14.0, 25, 7, "낙관적 락\n(version 컬럼 + 재시도)", P["green"])
    node(d, 15, 4.6, 25, 7, "분산 락\n(Redis SET NX 등)", P["blue"])

    # 시작 -> Q1
    d.arrow(50, 46.1, 50, 43.7)
    # Q1 높음 -> Q2
    d.arrow(50, 34.5, 50, 31.1)
    tag(d, 52, 32.8, "높음", ha="left")
    # Q1 낮음 -> 낙관적 락 (오른쪽으로 갔다가 아래로)
    d.ax.plot([63, 86], [39.0, 39.0], color=P["accent"], lw=1.8, zorder=4)
    d.arrow(86, 39.0, 86, 17.7)
    tag(d, 74.5, 40.7, "낮음")
    # Q2 아니오 -> 비관적 락
    d.arrow(38, 26.5, 27.7, 26.5)
    tag(d, 32.8, 28.2, "아니오")
    # Q2 예 -> Q3
    d.arrow(50, 22.0, 50, 19.1)
    tag(d, 52, 20.6, "예", ha="left")
    # Q3 아니오 -> 낙관적 락
    d.arrow(65, 14.0, 73.3, 14.0)
    tag(d, 69.2, 15.7, "아니오")
    # Q3 예 -> 분산 락 (왼쪽으로 갔다가 아래로)
    d.ax.plot([35, 15], [14.0, 14.0], color=P["accent"], lw=1.8, zorder=4)
    d.arrow(15, 14.0, 15, 8.3)
    tag(d, 25, 15.7, "예")


diagram("21-decision-flow", draw, w=12, h=6.0, xmax=100, ymax=51.5)
