"""CH7 4절 DB를 먼저 갱신하고 캐시를 삭제할 때: 보통의 경우와 드물게 남는 경합 (light/dark PNG)."""
from _common import diagram

ROW_H = 5.6
HEAD_Y = 43


def panel(d, x0, label, label_color, cols, rows, result, result_bad):
    """cols: [(이름, 너비, 색)], rows: [(시각, 칸1, 칸2, DB 값, 캐시 값, 상태)].
    상태: None(보통), "brief"(잠깐 옛 값), "stale"(낡은 값이 남음)."""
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
    for i, (t, a, b, dbv, cv, state) in enumerate(rows):
        y = HEAD_Y - 1.2 - ROW_H * (i + 1) + ROW_H / 2
        (tx, tw), (ax_, aw), (bx, bw), (dx, dw), (cx, cw) = xs
        d.text(tx + tw / 2, y, t, size=8.6, color=P["dim"])
        for (cx0, cw0), s in (((ax_, aw), a), ((bx, bw), b)):
            if s:
                d.box(cx0 + 0.5, y - 2.1, cw0 - 1.0, 4.2, P["chip"], lw=1.0)
                d.text(cx0 + cw0 / 2, y, s, size=8.4)
        d.text(dx + dw / 2, y, dbv, size=9.2)
        if state == "stale":
            d.box(cx + 0.6, y - 2.1, cw - 1.2, 4.2, P["chip"], ec=P["orange"], lw=1.6)
            d.text(cx + cw / 2, y, cv, size=9.2, color=P["orange"], weight="bold")
        elif state == "brief":
            d.text(cx + cw / 2, y, cv + " (잠깐)", size=8.6, color=P["orange"])
        else:
            d.text(cx + cw / 2, y, cv, size=9.2, color=P["dim"] if cv == "없음" else None)
        d.ax.plot([x0, x], [y - ROW_H / 2, y - ROW_H / 2], color=P["edge"], lw=0.5, zorder=1)
    y_res = HEAD_Y - 1.2 - ROW_H * (len(rows) + 1) + ROW_H / 2 - 0.6
    color = P["orange"] if result_bad else P["accent"]
    d.box(x0 + 0.3, y_res - 2.3, x - x0 - 0.6, 4.6, P["chip"], ec=color, lw=1.6)
    d.text((x0 + x) / 2, y_res, result, size=9.2, weight="bold", color=color)


def draw(d):
    P = d.P
    cols = [("", 5, "gray"), ("쓰기", 13, "blue"), ("읽기", 13, "purple"),
            ("DB", 7, "green"), ("캐시", 9, "brown")]
    rows1 = [
        ("시작", "", "", "100", "100", None),
        ("t1", "DB에 200 쓰기", "", "200", "100", "brief"),
        ("t2", "캐시 삭제", "", "200", "없음", None),
        ("t3", "", "캐시 조회: 미스", "200", "없음", None),
        ("t4", "", "DB 조회: 200", "200", "없음", None),
        ("t5", "", "캐시에 200 쓰기", "200", "200", None),
    ]
    panel(d, 1, "보통의 경우: 다음 읽기가 새 값을 채움", P["accent"], cols, rows1,
          "결과: DB 200, 캐시 200", False)

    d.ax.plot([50, 50], [1, 52], color=P["edge"], lw=0.8, zorder=1)

    rows2 = [
        ("시작", "", "", "100", "없음", None),
        ("t1", "", "캐시 조회: 미스", "100", "없음", None),
        ("t2", "", "DB 조회: 100", "100", "없음", None),
        ("t3", "DB에 200 쓰기", "", "200", "없음", None),
        ("t4", "캐시 삭제", "", "200", "없음", None),
        ("t5", "", "캐시에 100 쓰기", "200", "100", "stale"),
    ]
    panel(d, 52, "드문 경우: 읽기가 쓰기를 감쌀 때", P["orange"], cols, rows2,
          "결과: DB 200, 캐시 100 (TTL까지)", True)


diagram("07-db-then-delete", draw, w=13, h=6.89, xmax=100, ymax=53)
