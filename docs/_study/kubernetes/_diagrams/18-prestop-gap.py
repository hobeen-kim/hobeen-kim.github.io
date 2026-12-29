"""18장 5절: preStop이 없을 때와 있을 때, 규칙이 바뀌는 때와 앱이 문을 닫는 때 (light/dark PNG)."""
from _common import diagram


def lane(d, y, title, close, gap):
    P = d.P
    d.box(1, y, 98, 19.5, P["chip"])
    d.text(3, y + 16.6, title, size=11.5, ha="left")
    x0, rule = 30, 46
    for dy, name in ((9.2, "노드의 규칙"), (2.4, "옛 파드")):
        d.text(15.5, y + dy + 2.1, name, size=10)
    d.box(x0, y + 9.2, rule - x0, 4.4, P["green"])
    d.text((x0 + rule) / 2, y + 11.4, "옛 파드로도 보낸다", size=9)
    d.box(rule, y + 9.2, 95 - rule, 4.4, P["bg"])
    d.text((rule + 95) / 2, y + 11.4, "새 파드로만 보낸다", size=9)
    d.box(x0, y + 2.4, close - x0, 4.4, P["blue"])
    d.text((x0 + close) / 2, y + 4.6, "받는다" if close - x0 < 12 else "preStop 5초 동안 계속 받는다", size=9)
    if gap:
        d.box(close, y + 2.4, rule - close, 4.4, P["bg"], ec=P["orange"])
        d.text((close + rule) / 2, y + 4.6, "거절", size=9, color=P["orange"])
        d.text((rule + 95) / 2, y + 4.6, "끝났다", size=9, color=P["dim"])
    else:
        d.text((close + 95) / 2, y + 4.6, "SIGTERM을 받고 끝난다", size=9, color=P["dim"])
    d.ax.plot([x0, x0], [y + 1.2, y + 14.6], color=P["dim"], lw=1.3, ls=(0, (4, 3)), zorder=6)
    d.text(x0, y + 16.6, "지우는 순간", size=9, color=P["dim"])


def draw(d):
    lane(d, 22, "preStop 없음", 37, True)
    lane(d, 1, "preStop 5초", 72, False)


diagram("18-prestop-gap", draw, w=11, h=4.7, ymax=42.5)
