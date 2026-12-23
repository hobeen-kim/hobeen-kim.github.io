"""CH18 5절 문턱을 옮길 때 FRR과 FAR이 거꾸로 움직이는 모습과 CER (light/dark PNG).

두 곡선은 본인과 남의 점수가 정규분포를 따른다고 놓고 셈한 것이다. 모양만 보이는 그림이라 눈금은 적지 않는다.
"""
from math import erf, sqrt

from _common import diagram

SIZE = 11.5
YMAX = 48
X0, X1, Y0, Y1 = 9.0, 96.0, 8.6, 43.0
GENUINE, IMPOSTOR, SPREAD = 0.70, 0.30, 0.135


def below(t, mean):
    return 0.5 * (1 + erf((t - mean) / (SPREAD * sqrt(2))))


def draw(d):
    P, ax = d.P, d.ax
    ts = [i / 200 for i in range(16, 185)]
    px = [X0 + (X1 - X0) * (t - ts[0]) / (ts[-1] - ts[0]) for t in ts]
    frr = [below(t, GENUINE) for t in ts]
    far = [1 - below(t, IMPOSTOR) for t in ts]
    ax.plot(px, [Y0 + (Y1 - Y0) * v for v in far], color=P["orange"], lw=2.6, zorder=3)
    ax.plot(px, [Y0 + (Y1 - Y0) * v for v in frr], color=P["accent"], lw=2.6, zorder=3)
    d.arrow(X0, Y0, X1 + 2.4, Y0, color=P["dim"], lw=1.4)
    d.arrow(X0, Y0, X0, Y1 + 2.4, color=P["dim"], lw=1.4)

    k = min(range(len(ts)), key=lambda i: abs(frr[i] - far[i]))
    cx, cy = px[k], Y0 + (Y1 - Y0) * frr[k]
    ax.plot([cx, cx], [Y0, cy], color=P["edge"], lw=1.2, ls=(0, (4, 3)), zorder=2)
    ax.plot([X0, cx], [cy, cy], color=P["edge"], lw=1.2, ls=(0, (4, 3)), zorder=2)
    ax.plot([cx], [cy], marker="o", ms=9, mfc=P["text"], mec=P["text"], zorder=6)
    d.text(cx, cy + 4.0, "CER (EER)", size=SIZE + 0.5, weight="bold")

    d.text(29.0, 38.2, "FAR", size=SIZE + 1.5, color=P["orange"], weight="bold", ha="left")
    d.text(29.0, 34.6, "남을 통과시킨다", size=SIZE - 0.5, ha="left")
    d.text(76.0, 38.2, "FRR", size=SIZE + 1.5, color=P["accent"], weight="bold", ha="right")
    d.text(76.0, 34.6, "본인을 거절한다", size=SIZE - 0.5, ha="right")
    d.text(X0 + 1.0, 4.4, "문턱이 낮다 (느슨하다)", size=SIZE - 0.5, color=P["dim"], ha="left")
    d.text(X1, 4.4, "문턱이 높다 (엄하다)", size=SIZE - 0.5, color=P["dim"], ha="right")
    ax.text(4.4, (Y0 + Y1) / 2, "오류율", fontsize=SIZE - 0.5, color=P["dim"], rotation=90, ha="center", va="center")


diagram("18-error-rates", draw, w=8.8, h=YMAX * 0.09, ymax=YMAX)
