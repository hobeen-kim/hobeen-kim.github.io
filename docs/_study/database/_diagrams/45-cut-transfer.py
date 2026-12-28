"""45장 1절: 5,000원을 보내다 끊겼을 때, 따로 보낸 두 문장과 트랜잭션으로 묶은 두 문장에 남는 것 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

H, CUT = 5.6, 45.5


def step(d, x, y, w, s, fc, done=True):
    P = d.P
    d.ax.add_patch(Rectangle((x, y - H / 2), w, H, facecolor=fc if done else P["bg"], edgecolor=P["edge"], lw=1.2,
                             ls="-" if done else (0, (3, 3)), zorder=3))
    d.text(x + w / 2, y, s, size=9.5, color=None if done else P["dim"])


def draw(d):
    P = d.P
    up, down = 23.4, 8.2
    d.text(1, up + 5.9, "문장을 따로 보내면", size=10.5, ha="left")
    step(d, 14, up, 19, "민지네 농장에서\n5,000원을 뺀다", P["blue"])
    d.ax.text(37.4, up, "COMMIT", fontsize=9, color=P["orange"], ha="center", va="center", zorder=6,
              bbox=dict(boxstyle="round,pad=0.35", fc=P["bg"], ec=P["orange"], lw=1.4))
    step(d, 51, up, 19, "초록영농조합에\n5,000원을 더한다", P["blue"], done=False)
    d.text(80, up, "45,000원과 20,000원\n5,000원이 사라졌다", size=10, color=P["orange"], ha="left")

    d.text(1, down + 5.9, "트랜잭션으로 묶으면", size=10.5, ha="left")
    d.ax.add_patch(Rectangle((1, down - H / 2 - 1.2), CUT - 1, H + 2.4, facecolor=P["purple"], edgecolor="none", zorder=1))
    step(d, 2.2, down, 10.4, "START\nTRANSACTION", P["chip"])
    step(d, 14, down, 19, "민지네 농장에서\n5,000원을 뺀다", P["blue"])
    step(d, 51, down, 19, "초록영농조합에\n5,000원을 더한다", P["blue"], done=False)
    step(d, 71.4, down, 7.2, "COMMIT", P["chip"], done=False)
    d.text(80, down, "50,000원과 20,000원\n처음 그대로다", size=10, color=P["accent"], ha="left")

    d.ax.plot([CUT, CUT], [2.6, 28.2], color=P["orange"], lw=2.2, zorder=5)
    d.text(CUT, 29.7, "여기서 끊긴다", size=10, color=P["orange"])


diagram("45-cut-transfer", draw, w=10, h=3.1, xmax=100, ymax=31)
