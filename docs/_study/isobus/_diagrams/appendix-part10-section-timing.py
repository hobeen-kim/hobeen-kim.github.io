"""부록 Part 10 F.3.5.5: 섹션을 켜고 끄는 명령, 응답, 실제 상태의 시간 순서 (light/dark PNG)."""
from matplotlib.patches import Circle, Polygon

from _common import diagram

SERVER, CLIENT, OFF, ON = 37.5, 24.5, 8.6, 15.6
T = {1: 21, 2: 35, 3: 47, 4: 53, 5: 62, 6: 77, 7: 84, 8: 92}


def line(d, *pts, color="dim", lw=1.4, ls="-"):
    d.ax.plot([p[0] for p in pts], [p[1] for p in pts], color=d.P[color], lw=lw, ls=ls, zorder=1)


def label(d, y, text):
    d.text(1.2, y, text, size=9.6, weight="bold", ha="left")


def position(d, x, n):
    d.ax.add_patch(Circle((x, 45.2), 1.5, facecolor=d.P["brown"], edgecolor=d.P["edge"], lw=1.2, zorder=4))
    d.text(x, 45.2, str(n), size=9.4)
    line(d, (x, 43.7), (x, SERVER), ls=":", lw=1.2)


def order(d, t, what, state):
    P = d.P
    d.arrow(t - 1.0, SERVER, t - 1.0, CLIENT, color=P["orange"], lw=1.8)
    d.text(t - 1.9, 31.0, f"290 명령\n{what}", size=9, color=P["orange"], ha="right")
    d.arrow(t + 1.0, CLIENT, t + 1.0, SERVER, color=P["accent"], lw=1.8)
    d.text(t + 1.9, 31.0, f"290 응답\n161 {state}", size=9, color=P["accent"], ha="left")


def draw(d):
    P = d.P
    label(d, 45.2, "TC가 받은 위치")
    label(d, SERVER, "TC 서버")
    label(d, CLIENT, "클라이언트")
    label(d, 12.1, "섹션의\n실제 상태")
    for y in (SERVER, CLIENT):
        line(d, (15, y), (99, y), lw=1.8)
    for x, n in ((31, 1), (57, 2), (73, 3)):
        position(d, x, n)

    # 일정한 간격으로 보내는 161
    for n in (1, 3, 5, 8):
        d.arrow(T[n], CLIENT, T[n], SERVER, color=P["dim"], lw=1.3)
        d.text(T[n] + 0.8, 34.6, "161", size=8.6, color=P["dim"], ha="left")
    order(d, T[2], "켜기", "켜짐")
    order(d, T[6], "끄기", "꺼짐")
    for n, x in T.items():
        d.text(x, 22.2, f"T{n}", size=9, color=P["dim"])

    # 섹션의 실제 상태
    shape = [(15, OFF), (T[2], OFF), (T[4], ON), (T[6], ON), (T[7], OFF), (99, OFF)]
    d.ax.add_patch(Polygon([(T[2], OFF), (T[4], ON), (T[6], ON), (T[7], OFF)], closed=True,
                           facecolor=P["green"], edgecolor="none", zorder=0))
    d.ax.plot([p[0] for p in shape], [p[1] for p in shape], color=P["text"], lw=1.8, zorder=3)
    d.text((T[4] + T[6]) / 2, 12.0, "다 켜짐", size=9.4)
    d.text(24, 10.2, "꺼짐", size=9.4)
    d.text(93, 10.2, "꺼짐", size=9.4)
    for n in (2, 4, 6, 7):
        line(d, (T[n], 20.8), (T[n], 4.2), ls=":", lw=1.2)
    for a, b, text in ((2, 4, "켜는 시간 (DDI 205)"), (6, 7, "끄는 시간 (DDI 206)")):
        d.arrow(T[a], 5.2, T[b], 5.2, color=P["violet"], lw=1.6, style="<|-|>")
        d.text((T[a] + T[b]) / 2, 2.6, text, size=9.2, color=P["violet"])


diagram("appendix-part10-section-timing", draw, w=12, h=6.0, xmax=100, ymax=49)
