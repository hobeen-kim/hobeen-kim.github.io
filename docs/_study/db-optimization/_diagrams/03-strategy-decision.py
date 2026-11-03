"""3장 6절 N+1 해결 전략 고르기 결정 트리 (light/dark PNG)."""
from _common import diagram
from matplotlib.patches import Polygon


def diamond(d, cx, cy, w, h, label):
    P = d.P
    d.ax.add_patch(Polygon([(cx - w / 2, cy), (cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2)],
                           closed=True, facecolor=P["purple"], edgecolor=P["edge"], lw=1.4, zorder=2))
    d.text(cx, cy, label, size=9.6, weight="bold")


def leaf(d, x, y, w, h, label, ec):
    d.box(x, y, w, h, d.P["chip"], ec=ec, lw=1.6)
    d.text(x + w / 2, y + h / 2, label, size=9.4, weight="bold", color=ec)


def line(d, xs, ys, color):
    d.ax.plot(xs, ys, color=color, lw=1.8, zorder=1)


def draw(d):
    P = d.P
    d.box(2, 21, 15, 10, P["blue"])
    d.text(9.5, 26, "N+1 발생 확인\n(SQL 로그)", size=9.4, weight="bold")
    d.arrow(17.3, 26, 21.7, 26)

    # D1 페이징 필요?
    diamond(d, 31, 26, 18, 13, "페이징\n필요?")
    line(d, [31, 31], [32.5, 42.5], P["accent"])
    d.arrow(30.9, 42.5, 39.8, 42.5, color=P["accent"])
    d.text(32.2, 37.5, "예", size=9.4, color=P["accent"], ha="left", weight="bold")
    leaf(d, 40, 38.5, 22, 8, "Batch Size 사용", P["accent"])
    d.arrow(40.1, 26, 47.8, 26, color=P["orange"])
    d.text(44, 28.3, "아니오", size=9, color=P["orange"])

    # D2 컬렉션 여러 개?
    diamond(d, 57, 26, 18, 13, "컬렉션\n여러 개?")
    d.arrow(57, 19.4, 57, 11.3, color=P["orange"])
    d.text(58.2, 15.5, "아니오", size=9, color=P["orange"], ha="left")
    leaf(d, 43, 2.5, 28, 8.6, "Fetch Join 또는\n@EntityGraph", P["orange"])
    d.arrow(66.1, 26, 72.3, 26, color=P["accent"])
    d.text(69.2, 28.3, "예", size=9.4, color=P["accent"], weight="bold")

    # D3 순서 중요?
    diamond(d, 81, 26, 17, 12, "순서\n중요?")
    d.arrow(81, 32, 81, 38.3, color=P["violet"])
    d.text(82.2, 35, "아니오", size=9, color=P["violet"], ha="left")
    leaf(d, 66, 38.5, 31, 8, "Set으로 변경 후 Fetch Join", P["violet"])
    d.arrow(81, 20, 81, 11.3, color=P["accent"])
    d.text(82.2, 15.5, "예", size=9.4, color=P["accent"], ha="left", weight="bold")
    leaf(d, 74, 2.5, 25, 8.6, "Batch Size 사용\n또는 쿼리 분리", P["accent"])


diagram("03-strategy-decision", draw, w=12, h=6, xmax=100, ymax=50)
