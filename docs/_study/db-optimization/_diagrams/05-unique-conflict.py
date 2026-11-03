"""CH5 4절 soft delete와 유니크 제약: 일반 UNIQUE와 부분 유니크 인덱스 비교 (light/dark PNG)."""
from _common import diagram

H = 3.6
COLS = [("id", 5), ("email", 17), ("deleted_at", 15)]


def table(d, x, y_top, rows):
    """rows: [(값들, 탈퇴 여부)]. y_top은 머리칸 위쪽."""
    P = d.P
    cx = x
    for name, w in COLS:
        d.box(cx, y_top - H, w, H, P["gray"], lw=1.0)
        d.text(cx + w / 2, y_top - H / 2, name, size=8.8, weight="bold")
        cx += w
    for i, (vals, left) in enumerate(rows):
        y = y_top - H * (i + 2)
        cx = x
        for (name, w), v in zip(COLS, vals):
            d.box(cx, y, w, H, P["chip"], lw=1.0)
            d.text(cx + w / 2, y + H / 2, v, size=8.6, color=P["dim"] if left else None)
            cx += w


def index_box(d, x, y, w, h, entries):
    P = d.P
    d.box(x, y, w, h, P["purple"], lw=1.2)
    d.text(x + w / 2, y + h - 2.2, "유니크 인덱스", size=9, weight="bold")
    for i, s in enumerate(entries):
        yy = y + h - 5.4 - i * 4.2
        d.box(x + 1.5, yy - 1.7, w - 3, 3.4, P["chip"], lw=1.0)
        d.text(x + w / 2, yy, s, size=8.6)


def result(d, x, y, w, s, ok):
    P = d.P
    c = P["accent"] if ok else P["orange"]
    d.box(x, y, w, 4.2, P["chip"], ec=c, lw=1.6)
    d.text(x + w / 2, y + 2.1, s, size=8.8, color=c, weight="bold")


def draw(d):
    P = d.P
    # 왼쪽: 일반 UNIQUE
    x0 = 1
    d.text(x0, 48.3, "UNIQUE (email)", size=10.2, weight="bold", ha="left")
    table(d, x0, 45, [(("1", "kim@example.com", "2026-11-03"), True)])
    d.text(x0 + 38, 39.6, "탈퇴", size=8.8, color=P["dim"], ha="left")
    index_box(d, x0 + 4, 21.5, 29, 10, ["kim@example.com → 1"])
    d.box(x0, 9.5, 37, 4.2, P["blue"], lw=1.2)
    d.text(x0 + 18.5, 11.6, "INSERT (2, 'kim@example.com', NULL)", size=8.6)
    d.arrow(x0 + 18.5, 13.9, x0 + 18.5, 21.3, color=P["orange"])
    result(d, x0, 2.5, 37, "충돌: 탈퇴한 행이 이메일을 쥐고 있다", False)

    d.ax.plot([47, 47], [1, 49], color=P["edge"], lw=0.8, zorder=1)

    # 오른쪽: 부분 유니크 인덱스
    x1 = 49
    d.text(x1, 48.3, "부분 유니크 인덱스 (WHERE deleted_at IS NULL)", size=10.2, weight="bold", ha="left")
    table(d, x1, 45, [(("1", "kim@example.com", "2026-11-03"), True),
                      (("2", "kim@example.com", "NULL"), False)])
    d.text(x1 + 38, 39.6, "탈퇴", size=8.8, color=P["dim"], ha="left")
    d.text(x1 + 38, 36.0, "재가입 성공", size=8.8, color=P["accent"], ha="left", weight="bold")
    index_box(d, x1 + 4, 21.5, 29, 10, ["kim@example.com → 2"])
    d.text(x1 + 35, 26.5, "1번 행은\n인덱스에 없다", size=8.6, color=P["dim"], ha="left")
    d.box(x1, 9.5, 37, 4.2, P["blue"], lw=1.2)
    d.text(x1 + 18.5, 11.6, "INSERT (3, 'kim@example.com', NULL)", size=8.6)
    d.arrow(x1 + 18.5, 13.9, x1 + 18.5, 21.3, color=P["orange"])
    result(d, x1, 2.5, 37, "충돌: 활성 회원끼리는 여전히 막는다", False)


diagram("05-unique-conflict", draw, w=13, h=6.5, xmax=100, ymax=50)
