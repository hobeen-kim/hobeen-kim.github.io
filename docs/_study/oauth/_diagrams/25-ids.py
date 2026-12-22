"""CH25 2절 sub, sid, azp, jti가 저마다 가리키는 것 (light/dark PNG)."""
from _common import diagram

COLS = [(9.5, "누구", "sub"), (34, "어느 로그인", "sid"), (59.5, "어느 앱", "azp"), (86, "어느 토큰", "jti")]
W = (15, 22, 18, 7.2)


def draw(d):
    P = d.P
    for x, name, claim in COLS:
        d.text(x, 43.4, name, size=11)
        d.text(x, 40.4, claim, size=10, color=P["dim"])

    def link(x1, y1, x2, y2, hot=False):
        d.arrow(x1, y1, x2, y2, color=P["orange"] if hot else P["edge"], lw=2.0 if hot else 1.3)

    # 사람
    d.box(COLS[0][0] - W[0] / 2, 16.6, W[0], 6.8, P["gray"])
    d.text(COLS[0][0], 20, "민지", size=11)

    # 로그인 둘
    for y, s, hot in ((28.6, "어제 낮의 로그인", False), (8.6, "새벽 3시 5분의 로그인", True)):
        d.box(COLS[1][0] - W[1] / 2, y - 3.4, W[1], 6.8, P["purple"], ec=P["orange"] if hot else None, lw=2.0 if hot else 1.4)
        d.text(COLS[1][0], y, s, size=10.5)
        link(COLS[0][0] + W[0] / 2 + 0.6, 20, COLS[1][0] - W[1] / 2 - 0.6, y, hot)

    # 앱과 토큰
    for y, app, frm, hot in ((33.2, "새싹농장 웹", 28.6, False), (24.0, "수확일지", 28.6, False), (8.6, "새싹농장 웹", 8.6, True)):
        d.box(COLS[2][0] - W[2] / 2, y - 3.0, W[2], 6.0, P["blue"], ec=P["orange"] if hot else None, lw=2.0 if hot else 1.4)
        d.text(COLS[2][0], y, app, size=10.5)
        link(COLS[1][0] + W[1] / 2 + 0.6, frm, COLS[2][0] - W[2] / 2 - 0.6, y, hot)
        for i, x in enumerate((77.4, 86.0, 94.6)):
            mine = hot and i == 1
            d.box(x - W[3] / 2, y - 2.4, W[3], 4.8, P["chip"], ec=P["orange"] if mine else None, lw=2.0 if mine else 1.2)
            d.text(x, y, ("95c7…", "d499…", "091f…")[i] if hot else "…", size=9.2)
        link(COLS[2][0] + W[2] / 2 + 0.4, y, 77.4 - W[3] / 2 - 0.3, y, hot)
    d.text(86.0, 3.0, "기록을 지운 토큰", size=9.6, color=P["orange"])


diagram("25-ids", draw, w=10.5, h=4.7, ymax=46)
