"""CH87 3절 찾은 취약점 한 건이 대장에서 닫힐 때까지 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 34
W, H = 18.4, 8.0
TOP, LOW = 18.6, 2.4
XS = [1.2, 27.4, 53.6, 80.2]


def draw(d):
    P, ax = d.P, d.ax

    def node(x, y, color, name, sub="", **kw):
        d.box(x, y, W, H, P[color], **kw)
        if sub:
            d.text(x + W / 2, y + H * 0.67, name, size=SIZE, weight="bold")
            d.text(x + W / 2, y + H * 0.29, sub, size=SIZE - 0.8)
        else:
            d.text(x + W / 2, y + H / 2, name, size=SIZE, weight="bold")

    node(XS[0], TOP, "gray", "발견", "대장에 적는다")
    node(XS[1], TOP, "blue", "조치", "담당과 기한")
    node(XS[2], TOP, "purple", "이행 점검", "같은 방법으로 잰다")
    node(XS[3], TOP, "green", "닫는다", ec=P["accent"], lw=2.2)
    node(XS[1], LOW, "brown", "보완 대책", "책임자의 승인", ec=P["orange"])
    node(XS[0], LOW, "chip", "다시 볼 날")

    mid = TOP + H / 2
    for i, word in ((0, ""), (1, ""), (2, "양호")):
        d.arrow(XS[i] + W + 0.3, mid, XS[i + 1] - 0.3, mid)
        if word:
            d.text((XS[i] + W + XS[i + 1]) / 2, mid + 2.0, word, size=SIZE - 0.5, color=P["accent"])

    # 아직 취약하면 다시 조치한다
    a, b, y = XS[2] + W / 2, XS[1] + W / 2, TOP + H
    ax.plot([a, a, b, b], [y + 0.3, y + 3.4, y + 3.4, y + 2.6], color=P["orange"], lw=1.8, ls="--", zorder=4)
    d.arrow(b, y + 3.0, b, y, color=P["orange"])
    d.text((a + b) / 2, y + 5.2, "아직 취약", size=SIZE - 0.5, color=P["orange"])

    # 고칠 수 없으면 닫지 않고 돌아온다
    d.arrow(b, TOP - 0.3, b, LOW + H + 0.3, color=P["orange"])
    d.text(b + 1.4, (TOP + LOW + H) / 2, "고칠 수 없다", size=SIZE - 0.5, color=P["orange"], ha="left")
    d.arrow(XS[1] - 0.3, LOW + H / 2, XS[0] + W + 0.3, LOW + H / 2, color=P["orange"])
    d.arrow(XS[0] + W / 2, LOW + H + 0.3, XS[0] + W / 2, TOP - 0.3, color=P["orange"])
    d.text(XS[0] + W / 2 + 1.4, (TOP + LOW + H) / 2, "다시 점검", size=SIZE - 0.5, color=P["orange"], ha="left")


diagram("87-finding-lifecycle", draw, w=9.6, h=YMAX * 0.108, ymax=YMAX)
