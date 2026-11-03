"""21장 그림: 비관적 락(SELECT ... FOR UPDATE) 흐름. 원본 mermaid 시퀀스의 앞부분을 옮겼다."""
from matplotlib.patches import Patch

from _common import diagram


def lane(d, x, name, fc):
    P = d.P
    d.box(x - 9, 43, 18, 5, fc)
    d.text(x, 45.5, name, size=11)
    d.ax.plot([x, x], [1.5, 42.8], color=P["edge"], lw=1.1, ls=(0, (4, 3)), zorder=1)


def label(d, x, y, s, color, size=10):
    d.ax.text(x, y, s, fontsize=size, color=color, ha="center", va="center", zorder=6,
              bbox=dict(facecolor=d.P["bg"], edgecolor="none", pad=1.2))


def draw(d):
    P = d.P
    x1, xdb, x2 = 12, 50, 88
    lane(d, x1, "클라이언트 1", P["blue"])
    lane(d, xdb, "데이터베이스", P["green"])
    lane(d, x2, "클라이언트 2", P["blue"])

    # 락을 쥔 구간(데이터베이스 생명선 위)과 기다리는 구간(클라이언트 2 생명선 위)
    d.box(xdb - 1.2, 21.3, 2.4, 17.7, P["accent"], ec=P["accent"], lw=0, r=0.0, alpha=0.55)
    d.box(xdb - 1.2, 4.3, 2.4, 10.7, P["violet"], ec=P["violet"], lw=0, r=0.0, alpha=0.55)
    d.box(x2 - 1.2, 15, 2.4, 18, P["orange"], ec=P["orange"], lw=0, r=0.0, alpha=0.45)

    msgs = [
        (39, x1, xdb, "SELECT ... FOR UPDATE (X 락 획득)", "accent", "-"),
        (33, x2, xdb, "SELECT ... FOR UPDATE (대기)", "orange", "--"),
        (27, x1, xdb, "UPDATE stock = 9", "text", "-"),
        (21.3, x1, xdb, "COMMIT (락 해제)", "text", "-"),
        (15, xdb, x2, "락 획득 허용", "accent", "--"),
        (9.6, x2, xdb, "UPDATE stock = 8", "text", "-"),
        (4.3, x2, xdb, "COMMIT", "text", "-"),
    ]
    for y, a, b, text, ckey, ls in msgs:
        color = P[ckey] if ckey != "text" else P["dim"]
        off = 1.4 if b > a else -1.4
        d.arrow(a, y, b - off, y, color=color, ls=ls)
        label(d, (a + b) / 2, y + 2.0, text, P[ckey] if ckey != "text" else P["text"])

    d.ax.legend(handles=[
        Patch(facecolor=P["accent"], alpha=0.55, label="클라이언트 1이 쥔 X 락"),
        Patch(facecolor=P["violet"], alpha=0.55, label="클라이언트 2가 쥔 X 락"),
        Patch(facecolor=P["orange"], alpha=0.45, label="락을 기다리는 시간"),
    ], loc="lower left", bbox_to_anchor=(0.005, 0.005), fontsize=9, framealpha=1.0,
        facecolor=P["bg"], edgecolor=P["bg"], labelcolor=P["dim"])


diagram("21-pessimistic-flow", draw, w=12, h=5.6, xmax=100, ymax=49)
