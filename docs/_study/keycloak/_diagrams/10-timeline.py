"""CH10 1절 액세스 토큰, 유휴 시간, 최대 시간이 겹치는 시간표 (light/dark PNG)."""
from matplotlib.patches import Polygon

from _common import diagram

L, R = 17.5, 97.5                       # 시간 축의 왼쪽 끝과 오른쪽 끝


def draw(d):
    P, ax = d.P, d.ax

    def vline(x, y1, y2, color, ls=(0, (3, 3)), lw=1.1):
        ax.plot([x, x], [y1, y2], color=color, lw=lw, ls=ls, zorder=3)

    # ---------------------------------------------------------------- 하루
    h = lambda t: L + (t - 8) * (R - L) / 10.6         # 8시부터의 시각
    d.text(1.5, 64.0, "하루", size=11.5, ha="left")
    d.text(L - 1.6, 60.6, "민지가 하는 일", size=10, ha="right")
    for a, b, s in ((8, 11 + 5 / 6, "일한다"), (12 + 2 / 3, 18, "일한다")):
        d.box(h(a), 58.9, h(b) - h(a), 3.4, P["gray"])
        d.text(h((a + b) / 2), 60.6, s, size=9.5)
    d.text(h(12.25), 60.6, "점심", size=9.5, color=P["dim"])

    d.text(L - 1.6, 54.8, "로그인", size=10, ha="right")
    d.box(h(8), 53.1, h(12 + 1 / 3) - h(8), 3.4, P["purple"])
    d.text(h(10.1), 54.8, "아침에 한 로그인", size=9.5)
    d.box(h(12 + 2 / 3), 53.1, R - h(12 + 2 / 3), 3.4, P["bg"], ec=P["orange"])
    d.text(h(15.5), 54.8, "다시 한 로그인", size=9.5)

    d.text(L - 1.6, 49.0, "점심을 걸렀다면", size=10, ha="right", color=P["dim"])
    d.box(h(8), 47.3, h(18) - h(8), 3.4, P["brown"])
    d.text(h(13), 49.0, "SSO Session Max(10시간)가 다 되어 18시에 끝난다", size=9.5)

    ax.plot([L, R], [43.8, 43.8], color=P["edge"], lw=1.1)
    for t in (8, 10, 12, 14, 16, 18):
        ax.plot([h(t)] * 2, [43.4, 44.2], color=P["edge"], lw=1.1)
        d.text(h(t), 42.1, f"{t}시", size=9.2, color=P["dim"])

    # ------------------------------------------------- 점심 무렵을 늘려 본다
    m = lambda t: L + (t - 35) * (R - L) / 76           # 11시부터의 분. 11:35 ~ 12:51
    ax.add_patch(Polygon(
        [(h(11 + 35 / 60), 43.8), (h(12.85), 43.8), (R, 36.6), (L, 36.6)],
        closed=True, facecolor=P["chip"], edgecolor="none", zorder=0))
    d.box(L, 4.4, R - L, 32.2, P["chip"], ec=P["chip"], lw=0.1, r=0.005)
    d.text(1.5, 34.4, "점심 무렵", size=11.5, ha="left")

    # 액세스 토큰: 5분짜리가 갱신할 때마다 새로 온다
    d.text(L - 1.6, 28.6, "액세스 토큰\n(5분)", size=10, ha="right")
    for t in (35, 40, 45, 50):
        d.box(m(t) + 0.2, 26.9, m(5) - m(0) - 0.4, 3.4, P["blue"])

    # 유휴 시간: 갱신할 때마다 30분을 처음부터 다시 잰다
    d.text(L - 1.6, 19.4, "SSO Session Idle\n(30분)", size=10, ha="right")
    for i, t in enumerate((40, 45, 50)):
        last = t == 50
        d.box(m(t), 21.8 - i * 3.0, m(30) - m(0), 2.3, P["purple"] if last else P["bg"],
              ec=P["edge"], lw=1.4 if last else 1.0)

    # 최대 시간: 아침 8시에 시작해 18시까지 간다
    d.text(L - 1.6, 10.4, "SSO Session Max\n(10시간)", size=10, ha="right")
    d.box(m(35), 9.2, m(80) - m(35), 2.4, P["brown"])
    d.text(m(67.5), 10.4, "18시까지는 아직 멀었다", size=9.2)

    for t, s, c in ((50, "마지막 갱신", "accent"), (80, "세션이 끝난다", "orange"),
                    (100, "돌아왔다", "orange")):
        vline(m(t), 5.6, 32.6, P[c])
        d.text(m(t), 34.4, s, size=9.8, color=P[c])
    d.text(m(90), 19.4, "로그인이\n풀려 있다", size=9.5, color=P["dim"])
    d.text(m(105.6), 19.4, "로그인\n화면", size=9.5)

    for t, s in ((50, "11:50"), (55, "11:55"), (80, "12:20"), (100, "12:40")):
        ax.plot([m(t)] * 2, [4.0, 4.9], color=P["edge"], lw=1.1)
        d.text(m(t), 2.4, s, size=9.2, color=P["dim"])
    vline(m(55), 5.6, 26.6, P["edge"], ls=(0, (1, 3)), lw=0.9)


diagram("10-timeline", draw, w=11, h=6.6, ymax=66)
