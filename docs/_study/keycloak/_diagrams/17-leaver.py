"""17장 5절: LDAP에서 지운 직원이 권장 설정에서 언제까지 버티나."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    x0, x15, x20, x1 = 30, 63, 74, 97
    for x, t in ((x0, "LDAP에서\n지운 때"), (x15, "15분"), (x20, "20분")):
        ax.plot([x, x], [3, 34], color=P["edge"], lw=1.0, ls=(0, (3, 4)), zorder=1)
        d.text(x, 37.4, t, size=10.5, color=P["dim"])
    rows = [
        (27.5, "새로 로그인하기", None, None, None),
        (17, "열려 있던 세션,\n토큰 갱신", x0, x15, "사용자 캐시가 남은 동안 이어진다"),
        (6.5, "이미 나간\n액세스 토큰", x0, x20, "마지막 갱신에서 받은 토큰이 5분 더 통한다"),
    ]
    for y, who, a, b, label in rows:
        d.text(14, y, who, size=11)
        if a:
            d.box(a, y - 3, b - a, 6, P["brown"], ec=P["orange"], lw=2.0)
            d.text((a + b) / 2, y, label, size=9.8)
        start = b or x0
        d.box(start, y - 3, x1 - start, 6, P["gray"])
        d.text((start + x1) / 2, y, "막힌다", size=10.2, color=P["dim"])


diagram("17-leaver", draw, w=10.5, h=4.2, ymax=41)
