"""56장 3절: 지난 일을 얼마나 거슬러 볼 수 있나 (light/dark PNG)."""
from _common import diagram

X = {"nine": 33, "deploy": 55, "hour": 80, "now": 94}


def draw(d):
    P = d.P
    rows = [(27, "kubectl top", None, "마지막에 잰 값 하나", "accent"),
            (20, "이벤트", "hour", "한 시간", "accent"),
            (13, "kubectl logs", "deploy", "파드가 떠 있는 동안", "accent"),
            (5.6, "모아 둔 것", 24, "정해 둔 날까지", "violet")]
    for x, s in ((X["nine"], "어제\n아침 아홉 시"), (X["deploy"], "어제 오후\n새 판 배포"), (X["hour"], "한 시간 전"), (X["now"], "지금")):
        d.text(x, 37, s, size=9.8, color=P["orange"] if x == X["nine"] else P["dim"])
    d.ax.plot([X["nine"]] * 2, [2.5, 34], color=P["orange"], lw=1.6, ls="--", zorder=1)
    d.ax.plot([X["now"]] * 2, [2.5, 34], color=P["edge"], lw=1.2, zorder=1)
    for x in ("deploy", "hour"):
        d.ax.plot([X[x]] * 2, [2.5, 34], color=P["edge"], lw=0.8, ls=":", zorder=1)
    for y, name, start, memo, color in rows:
        d.text(2, y, name, size=11, ha="left")
        if start is None:
            d.ax.plot([X["now"]], [y], "o", ms=11, color=P[color], zorder=4)
            d.text(X["now"] - 2.4, y, memo, size=9.5, color=P["dim"], ha="right")
            continue
        x0 = X.get(start, start) if isinstance(start, str) else start
        d.ax.plot([x0, X["now"]], [y, y], color=P[color], lw=9, solid_capstyle="butt", zorder=3)
        if x0 == X["hour"]:
            d.text(x0 - 1.5, y, memo, size=9.5, color=P["dim"], ha="right")
        else:
            d.text(x0 + 0.6, y - 2.8, memo, size=9.5, color=P["dim"], ha="left")


diagram("56-how-long", draw, w=10.5, h=4.6, ymax=41)
