"""3장 3절 해결 전략별 쿼리 수: N+1, Fetch Join, Batch Size, DTO 조회 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    lanes = [
        ("N+1 (그대로 두면)", P["brown"], "11번", P["orange"]),
        ("Fetch Join\n@EntityGraph", P["blue"], "1번", P["accent"]),
        ("Batch Size", P["purple"], "2번", P["accent"]),
        ("DTO 조회", P["green"], "1번", P["accent"]),
    ]
    top, lane_h, gap = 52, 10.5, 2.2
    for i, (name, fc, cnt, cc) in enumerate(lanes):
        y = top - (i + 1) * lane_h - i * gap
        d.box(1, y, 17, lane_h, fc)
        d.text(9.5, y + lane_h / 2, name, size=9.6, weight="bold")
        d.box(88, y + 1.5, 10.5, lane_h - 3, P["chip"], ec=cc, lw=1.4)
        d.text(93.25, y + lane_h / 2, cnt, size=11, weight="bold", color=cc)
        cy = y + lane_h / 2
        if i == 0:
            d.box(21, cy - 3, 13, 6, P["chip"], ec=P["accent"], lw=1.2)
            d.text(27.5, cy, "posts", size=8.8)
            for k in range(10):
                x = 35.5 + k * 4.2
                d.box(x, cy - 3, 3.7, 6, P["chip"], ec=P["orange"], lw=1.1)
                d.text(x + 1.85, cy, f"m{k + 1}", size=7.0, color=P["orange"])
            d.text(56, y - 0.2, "members where id = ?  × 10", size=8.2, color=P["dim"])
        elif i == 1:
            d.box(21, cy - 3, 50, 6, P["chip"], ec=P["accent"], lw=1.2)
            d.text(46, cy, "posts JOIN members (회원 컬럼까지 SELECT)", size=8.8)
        elif i == 2:
            d.box(21, cy - 3, 13, 6, P["chip"], ec=P["accent"], lw=1.2)
            d.text(27.5, cy, "posts", size=8.8)
            d.box(36, cy - 3, 40, 6, P["chip"], ec=P["violet"], lw=1.2)
            d.text(56, cy, "members where id IN (1, 2, ..., 10)", size=8.8)
        else:
            d.box(21, cy - 3, 50, 6, P["chip"], ec=P["accent"], lw=1.2)
            d.text(46, cy, "select p.title, m.name ... join (필요한 컬럼만)", size=8.8)
        d.arrow(78.5, cy, 87, cy, color=P["edge"], lw=1.2)


diagram("03-fix-strategies", draw, w=12, h=6.3, xmax=100, ymax=52.5)
