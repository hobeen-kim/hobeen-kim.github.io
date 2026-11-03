"""CH6 3절 카운터 경쟁 조건: 읽고 더하고 쓰기 vs 원자적 UPDATE 시간 순서 표 (light/dark PNG)."""
from _common import diagram

ROW_H = 5.6
HEAD_Y = 41


def panel(d, x0, label, label_color, rows, result, result_bad):
    """rows: [(시각, 요청 A, 요청 B, 값, 강조)]."""
    P = d.P
    d.text(x0, 48.5, label, size=10.2, weight="bold", ha="left", color=label_color)
    cols = [("", 5, "gray"), ("요청 A", 16, "blue"), ("요청 B", 16, "purple"),
            ("comment_count", 10, "green")]
    xs, x = [], x0
    for name, w, fc in cols:
        xs.append((x, w))
        if name:
            d.box(x + 0.3, HEAD_Y, w - 0.6, 4.4, P[fc])
            d.text(x + w / 2, HEAD_Y + 2.2, name, size=9, weight="bold")
        x += w
    for i, (t, a, b, v, bad) in enumerate(rows):
        y = HEAD_Y - 1.2 - ROW_H * (i + 1) + ROW_H / 2
        (tx, tw), (ax_, aw), (bx, bw), (vx, vw) = xs
        d.text(tx + tw / 2, y, t, size=8.6, color=P["dim"])
        for (cx0, cw0), s in (((ax_, aw), a), ((bx, bw), b)):
            if s:
                d.box(cx0 + 0.5, y - 2.3, cw0 - 1.0, 4.6, P["chip"], lw=1.0)
                d.text(cx0 + cw0 / 2, y, s, size=8.2)
        if bad:
            d.box(vx + 1.5, y - 2.1, vw - 3, 4.2, P["chip"], ec=P["orange"], lw=1.6)
            d.text(vx + vw / 2, y, v, size=9.4, color=P["orange"], weight="bold")
        else:
            d.text(vx + vw / 2, y, v, size=9.4)
        d.ax.plot([x0, x], [y - ROW_H / 2, y - ROW_H / 2], color=P["edge"], lw=0.5, zorder=1)
    y_res = HEAD_Y - 1.2 - ROW_H * (len(rows) + 1) + ROW_H / 2 - 0.6
    color = P["orange"] if result_bad else P["accent"]
    d.box(x0 + 0.3, y_res - 2.3, x - x0 - 0.6, 4.6, P["chip"], ec=color, lw=1.6)
    d.text((x0 + x) / 2, y_res, result, size=9.2, weight="bold", color=color)


def draw(d):
    P = d.P
    rows1 = [
        ("시작", "", "", "10", False),
        ("t1", "SELECT: 10 읽음", "", "10", False),
        ("t2", "", "SELECT: 10 읽음", "10", False),
        ("t3", "UPDATE: 10+1 = 11", "", "11", False),
        ("t4", "", "UPDATE: 10+1 = 11", "11", True),
    ]
    panel(d, 1, "읽고 더하고 쓰기", P["orange"], rows1, "결과: 11 (12여야 한다, 한 번이 사라짐)", True)

    d.ax.plot([50, 50], [1, 50], color=P["edge"], lw=0.8, zorder=1)

    rows2 = [
        ("시작", "", "", "10", False),
        ("t1", "UPDATE c = c + 1\n(행 락 획득)", "", "11", False),
        ("t2", "", "UPDATE c = c + 1\n(락 대기)", "11", False),
        ("t3", "COMMIT (락 해제)", "", "11", False),
        ("t4", "", "최신 값 11에 +1", "12", False),
    ]
    panel(d, 52, "원자적 UPDATE (c = comment_count)", P["accent"], rows2, "결과: 12 (정확)", False)


diagram("06-lost-update", draw, w=13, h=6.6, xmax=100, ymax=51)
