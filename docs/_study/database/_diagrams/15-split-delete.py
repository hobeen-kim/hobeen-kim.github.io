"""15장 6절: 27만 행을 한 번에 지울 때와 1만 행씩 지울 때, 다른 세션이 기다린 시간. 실제로 잰 값이다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

# 시작한 때와 끝난 때(밀리초). MySQL 8.4에서 두 세션을 같은 시각에 맞춰 놓고 쟀다
ONE = [(0, 366)]
ONE_WAIT = [(50, 369)]
SPLIT = [(0, 26), (26, 43), (43, 61), (61, 82), (82, 102), (102, 124), (124, 142), (143, 160), (160, 178),
         (178, 198), (198, 215), (216, 234), (234, 265), (265, 282), (282, 297), (297, 321), (321, 340),
         (340, 369), (369, 398), (398, 422), (422, 443), (443, 465), (465, 489), (489, 511), (511, 536),
         (539, 566), (567, 586)]
SPLIT_WAIT = [(50, 62), (73, 84), (94, 103), (114, 125), (135, 143), (154, 161), (171, 178), (189, 199),
              (209, 216), (227, 234), (245, 266), (276, 282), (292, 298), (308, 321), (331, 340), (352, 373),
              (383, 402), (412, 422), (432, 444), (454, 466), (476, 489), (500, 512), (522, 540), (551, 567)]
X0, X1, T = 26.0, 97.0, 600


def at(ms):
    return X0 + (X1 - X0) * ms / T


def lane(d, y, name, spans, h, color, edge):
    d.text(X0 - 1.6, y + h / 2 - 0.1, name, size=10, ha="right")
    for a, b in spans:
        d.ax.add_patch(Rectangle((at(a), y), at(b) - at(a), h, facecolor=color, edgecolor=edge, lw=0.8, zorder=3))


def draw(d):
    P = d.P
    d.text(1, 27.6, "27만 행을 한 문장으로", size=10.5, ha="left")
    lane(d, 22.6, "지우기", ONE, 3.0, P["blue"], P["edge"])
    lane(d, 18.9, "다른 세션의 기다림", ONE_WAIT, 1.6, P["orange"], P["bg"])
    d.text(X1, 27.6, "0.32초를 기다렸다", size=10, color=P["dim"], ha="right")

    d.text(1, 15.6, "1만 행씩 스물일곱 문장으로", size=10.5, ha="left")
    lane(d, 10.6, "지우기", SPLIT, 3.0, P["blue"], P["edge"])
    lane(d, 6.9, "다른 세션의 기다림", SPLIT_WAIT, 1.6, P["orange"], P["bg"])
    d.text(X1, 15.6, "가장 오래 기다린 때가 0.02초", size=10, color=P["dim"], ha="right")

    d.ax.plot([X0, X1], [4.4, 4.4], color=P["edge"], lw=1.0, zorder=1)
    for ms in range(0, T + 1, 100):
        for lo, hi in ((4.4, 14.2), (18.0, 26.2)):
            d.ax.plot([at(ms)] * 2, [lo, hi], color=P["edge"], lw=0.6, ls=(0, (2, 4)), zorder=0)
        d.text(at(ms), 2.6, "0초" if ms == 0 else f"{ms / 1000:.1f}", size=9, color=P["dim"])


diagram("15-split-delete", draw, w=10, h=2.95, xmax=100, ymax=29.5)
