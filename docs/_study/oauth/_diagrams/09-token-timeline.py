"""CH09 2절 액세스 토큰과 리프레시 토큰의 시간표 (light/dark PNG)."""
from _common import diagram

X0 = 20.0                               # 0분의 x 좌표. 1분이 1칸이다


def draw(d):
    P, ax = d.P, d.ax
    x = lambda m: X0 + m

    # 민지가 앱을 쓰는 구간
    d.text(18, 44.4, "민지가 하는 일", size=10.5, ha="right")
    for a, b, s in ((0, 15, "앱을 쓴다"), (25, 30, "쓴다"), (70, 77, "쓴다")):
        d.box(x(a), 42.6, b - a, 3.6, P["gray"])
        d.text(x((a + b) / 2), 44.4, s, size=9.5)
    d.text(x(50), 44.4, "자리를 비운다", size=9.5, color=P["dim"])

    # 일이 일어나는 때
    for m, s, c in ((0, "로그인", "accent"), (5, "갱신", "accent"), (10, "갱신", "accent"),
                    (25, "갱신", "accent"), (70, "다시 로그인", "orange")):
        d.text(x(m), 38.6, s, size=9.5, color=P[c])
        ax.plot([x(m)] * 2, [6.6, 37.2], color=P[c], lw=1.1, ls=(0, (3, 3)), zorder=3)

    # 액세스 토큰: 5분짜리
    d.text(18, 33.0, "액세스 토큰\n(5분)", size=10.5, ha="right")
    for a in (0, 5, 10, 25, 70):
        d.box(x(a) + 0.15, 31.2, 4.7, 3.6, P["blue"])

    # 리프레시 토큰: 받을 때마다 30분이 새로 시작된다
    d.text(18, 20.4, "리프레시 토큰\n(마지막으로 받은\n때부터 30분)", size=10.5, ha="right")
    for i, a in enumerate((0, 5, 10, 25)):
        d.box(x(a), 25.4 - i * 3.6, 30, 2.7, P["purple"])
    d.box(x(70), 11.0, 9.4, 2.7, P["purple"])
    ax.plot([x(55)] * 2, [6.6, 14.4], color=P["edge"], lw=1.1, ls=(0, (3, 3)), zorder=3)

    # 시간 눈금
    d.arrow(x(0), 6.4, x(79.4), 6.4, color=P["edge"], lw=1.2)
    for m in (0, 5, 10, 25, 55, 70):
        ax.plot([x(m)] * 2, [5.9, 6.9], color=P["edge"], lw=1.2)
        d.text(x(m), 4.2, f"{m}분", size=9.5, color=P["dim"])
    d.text(x(55), 1.8, "마지막 리프레시 토큰이 끝난다", size=9.5, color=P["dim"])


diagram("09-token-timeline", draw, w=10.5, h=5.0, ymax=48.5)
