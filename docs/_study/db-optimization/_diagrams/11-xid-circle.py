"""11장: 32비트 XID는 원형으로 비교된다. 현재 XID 기준 절반은 과거, 절반은 미래다."""
import math

from matplotlib.patches import Wedge, Circle

from _common import diagram


def ring(d, cx, cy, r, w, cur_deg, rowa_deg, rowa_past):
    P = d.P
    ax = d.ax
    # 과거: 현재에서 반시계 방향 180도, 미래: 시계 방향 180도 (XID는 시계 방향으로 증가)
    ax.add_patch(Wedge((cx, cy), r, cur_deg, cur_deg + 180, width=w,
                       facecolor=P["green"], edgecolor=P["edge"], lw=1.2))
    ax.add_patch(Wedge((cx, cy), r, cur_deg + 180, cur_deg + 360, width=w,
                       facecolor=P["gray"], edgecolor=P["edge"], lw=1.2))
    # 현재 XID 표시
    t = math.radians(cur_deg)
    ax.plot([cx + (r - w - 1.2) * math.cos(t), cx + (r + 1.6) * math.cos(t)],
            [cy + (r - w - 1.2) * math.sin(t), cy + (r + 1.6) * math.sin(t)],
            color=P["accent"], lw=2.6, zorder=6)
    d.text(cx + (r + 4.2) * math.cos(t), cy + (r + 3.4) * math.sin(t), "현재 XID",
           size=9.5, color=P["accent"], weight="bold")
    # 행 A의 xmin
    a = math.radians(rowa_deg)
    rm = r - w / 2
    col = P["text"] if rowa_past else P["orange"]
    ax.add_patch(Circle((cx + rm * math.cos(a), cy + rm * math.sin(a)), 1.25,
                        facecolor=col, edgecolor=P["bg"], lw=1.2, zorder=7))
    d.text(cx + (r + 5.5) * math.cos(a) - 1, cy + (r + 3.0) * math.sin(a), "행 A의 xmin",
           size=9, color=col, weight="bold")


def draw(d):
    P = d.P
    # 왼쪽: 지금
    ring(d, 27, 29, 15, 5, 90, 232, True)
    d.text(27, 29.8, "XID 공간", size=9, color=P["dim"])
    d.text(27, 26.6, "약 42억", size=9, color=P["dim"])
    d.text(6.5, 39, "과거\n약 21억 개", size=9.2, color=P["accent"])
    d.text(47.5, 39, "미래\n약 21억 개", size=9.2, color=P["dim"])
    d.text(27, 4.2, "행 A는 과거 쪽: 보인다", size=10, weight="bold")

    # 가운데 화살표
    d.arrow(52, 29, 64, 29)
    d.text(58, 33.2, "XID가 계속", size=8.8, color=P["dim"])
    d.text(58, 25.2, "늘어나면", size=8.8, color=P["dim"])

    # 오른쪽: 현재 XID가 시계 방향으로 나아간 뒤
    ring(d, 91, 29, 15, 5, 22, 232, False)
    d.text(91, 29.8, "XID 공간", size=9, color=P["dim"])
    d.text(91, 26.6, "약 42억", size=9, color=P["dim"])
    d.text(91, 4.2, "행 A가 미래 쪽으로 넘어감: 안 보인다", size=10, weight="bold", color=P["orange"])

    d.text(60, 52.5, "XID는 시계 방향으로 커진다. 초록 = 현재 XID보다 과거, 회색 = 미래",
           size=9, color=P["dim"])


diagram("11-xid-circle", draw, w=12, h=5.5, xmax=120, ymax=55)
