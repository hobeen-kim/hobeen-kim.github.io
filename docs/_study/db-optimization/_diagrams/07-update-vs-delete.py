"""CH7 4절 캐시 갱신과 캐시 선삭제가 틀어지는 두 경합: 시간 순서 표 (light/dark PNG)."""
from _common import diagram

ROW_H = 5.6
HEAD_Y = 43


def panel(d, x0, label, label_color, cols, rows, result, result_bad):
    """cols: [(이름, 너비, 색)], rows: [(시각, 칸1, 칸2, DB 값, 캐시 값, 낡음 여부)]."""
    P = d.P
    d.text(x0, 50.5, label, size=10.2, weight="bold", ha="left", color=label_color)
    xs = []
    x = x0
    for name, w, fc in cols:
        xs.append((x, w))
        if name:
            d.box(x + 0.3, HEAD_Y, w - 0.6, 4.6, P[fc])
            d.text(x + w / 2, HEAD_Y + 2.3, name, size=9.2, weight="bold")
        x += w
    for i, (t, a, b, dbv, cv, stale) in enumerate(rows):
        y = HEAD_Y - 1.2 - ROW_H * (i + 1) + ROW_H / 2
        (tx, tw), (ax_, aw), (bx, bw), (dx, dw), (cx, cw) = xs
        d.text(tx + tw / 2, y, t, size=8.6, color=P["dim"])
        for (cx0, cw0), s in (((ax_, aw), a), ((bx, bw), b)):
            if s:
                d.box(cx0 + 0.5, y - 2.1, cw0 - 1.0, 4.2, P["chip"], lw=1.0)
                d.text(cx0 + cw0 / 2, y, s, size=8.4)
        d.text(dx + dw / 2, y, dbv, size=9.2)
        if stale:
            d.box(cx + 0.6, y - 2.1, cw - 1.2, 4.2, P["chip"], ec=P["orange"], lw=1.6)
            d.text(cx + cw / 2, y, cv, size=9.2, color=P["orange"], weight="bold")
        else:
            d.text(cx + cw / 2, y, cv, size=9.2, color=P["dim"] if cv == "없음" else None)
        d.ax.plot([x0, x], [y - ROW_H / 2, y - ROW_H / 2], color=P["edge"], lw=0.5, zorder=1)
    y_res = HEAD_Y - 1.2 - ROW_H * (len(rows) + 1) + ROW_H / 2 - 0.6
    color = P["orange"] if result_bad else P["accent"]
    d.box(x0 + 0.3, y_res - 2.3, x - x0 - 0.6, 4.6, P["chip"], ec=color, lw=1.6)
    d.text((x0 + x) / 2, y_res, result, size=9.2, weight="bold", color=color)


def draw(d):
    P = d.P
    cols1 = [("", 5, "gray"), ("쓰기 1", 13.5, "blue"), ("쓰기 2", 13.5, "blue"),
             ("DB", 7.5, "green"), ("캐시", 8, "brown")]
    rows1 = [
        ("시작", "", "", "50", "50", False),
        ("t1", "DB에 100 쓰기", "", "100", "50", False),
        ("t2", "", "DB에 200 쓰기", "200", "50", False),
        ("t3", "", "캐시에 200 쓰기", "200", "200", False),
        ("t4", "캐시에 100 쓰기", "", "200", "100", True),
    ]
    panel(d, 1, "DB 갱신 후 캐시 갱신: 두 쓰기가 엇갈림", P["orange"], cols1, rows1,
          "결과: DB 200, 캐시 100 (낡은 값)", True)

    d.ax.plot([50, 50], [1, 52], color=P["edge"], lw=0.8, zorder=1)

    cols2 = [("", 5, "gray"), ("쓰기", 13.5, "blue"), ("읽기", 13.5, "purple"),
             ("DB", 7.5, "green"), ("캐시", 8, "brown")]
    rows2 = [
        ("시작", "", "", "100", "100", False),
        ("t1", "캐시 삭제", "", "100", "없음", False),
        ("t2", "", "캐시 조회: 미스", "100", "없음", False),
        ("t3", "", "DB 조회: 100", "100", "없음", False),
        ("t4", "DB에 200 쓰기", "", "200", "없음", False),
        ("t5", "", "캐시에 100 쓰기", "200", "100", True),
    ]
    panel(d, 52, "캐시 먼저 삭제 후 DB 갱신: 읽기가 끼어듦", P["orange"], cols2, rows2,
          "결과: DB 200, 캐시 100 (낡은 값)", True)


diagram("07-update-vs-delete", draw, w=13, h=6.89, xmax=100, ymax=53)
