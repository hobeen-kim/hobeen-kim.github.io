"""CH25 2절 갱신할 때마다 바뀌는 jti와 그대로인 sid의 시간표 (light/dark PNG)."""
from _common import diagram

X = lambda m: 23 + (m - 5.0) * 6.0        # 3시 m분의 x 좌표
LOGIN, R1, DEL, R2, END = 5.7, 10.63, 12.12, 15.6, 17.4


def draw(d):
    P, ax = d.P, d.ax
    for m, s, c in ((LOGIN, "로그인", "accent"), (R1, "갱신", "accent"), (R2, "갱신", "accent"), (DEL, "기록 삭제", "orange")):
        d.text(X(m), 38.6, s, size=10.2, color=P[c])
        ax.plot([X(m)] * 2, [13.4 if m == DEL else 7.0, 36.9], color=P[c], lw=1.1, ls=(0, (3, 3)), zorder=3)

    d.text(20, 31.2, "sid", size=11, ha="right")
    d.box(X(LOGIN), 28.6, X(END) - X(LOGIN), 5.2, P["purple"])
    d.text(X(8.2), 31.2, "r-QGMfGG…", size=10)
    d.text(X(13.9), 31.2, "로그인이 끝날 때까지 같다", size=10)

    d.text(20, 20.4, "액세스 토큰의 jti", size=11, ha="right")
    for a, b, s, hot in ((LOGIN, R1, "95c72604…", False), (R1, R2, "d4991afb…", True), (R2, END, "091f91fa…", False)):
        d.box(X(a) + 0.35, 17.8, X(b) - X(a) - 0.7, 5.2, P["blue"], ec=P["orange"] if hot else None, lw=2.0 if hot else 1.4)
        d.text(X((a + b) / 2) + (1.4 if hot else 0), 20.4, s, size=10)

    d.text(20, 10.4, "API의 기록", size=11, ha="right")
    d.box(X(DEL) - 5.2, 8.0, 10.4, 4.8, P["green"], ec=P["orange"], lw=2.0)
    d.text(X(DEL), 10.4, "삭제 1042", size=10)

    d.arrow(X(5.0), 6.2, X(END) + 1.6, 6.2, color=P["edge"], lw=1.2)
    for m, s in ((LOGIN, "03:05:41"), (R1, "03:10:38"), (DEL, "03:12:07"), (R2, "03:15:36")):
        ax.plot([X(m)] * 2, [5.7, 6.7], color=P["edge"], lw=1.2)
        d.text(X(m) + (-1.6 if m == R1 else 1.6 if m == DEL else 0), 3.6, s, size=9.5, color=P["dim"])


diagram("25-trace", draw, w=10.5, h=4.3, ymax=41)
