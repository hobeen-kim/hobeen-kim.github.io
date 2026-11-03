"""19장: SQL 표준 격리 수준 4단계와 각 단계에서 막는 이상 현상."""
from _common import diagram

LEVELS = [  # 아래에서 위로
    ("READ UNCOMMITTED", "", ("발생", "발생", "발생")),
    ("READ COMMITTED", "PostgreSQL·Oracle 기본", ("방지", "발생", "발생")),
    ("REPEATABLE READ", "MySQL(InnoDB) 기본", ("방지", "방지", "발생")),
    ("SERIALIZABLE", "", ("방지", "방지", "방지")),
]
COLS = ("Dirty Read", "Non-Repeatable Read", "Phantom Read")


def draw(d):
    P = d.P
    x0, wname = 15.0, 30.0
    cx = [47.0, 64.5, 82.0]
    cw = 16.0
    rh, gap, y0 = 8.4, 1.6, 3.0
    # 열 제목
    top = y0 + 4 * (rh + gap)
    for x, title in zip(cx, COLS):
        d.text(x + cw / 2, top + 2.6, title, size=11, weight="bold")
    for i, (name, note, cells) in enumerate(LEVELS):
        y = y0 + i * (rh + gap)
        d.box(x0, y, wname, rh, P["blue"], lw=1.4)
        if note:
            d.text(x0 + wname / 2, y + rh / 2 + 1.5, name, size=11.5, weight="bold")
            d.text(x0 + wname / 2, y + rh / 2 - 1.9, note, size=9.5, color=P["dim"])
        else:
            d.text(x0 + wname / 2, y + rh / 2, name, size=11.5, weight="bold")
        for x, c in zip(cx, cells):
            bad = c == "발생"
            d.box(x, y, cw, rh, P["brown"] if bad else P["green"],
                  ec=P["orange"] if bad else P["accent"], lw=1.6)
            d.text(x + cw / 2, y + rh / 2, c, size=11.5, weight="bold",
                   color=P["orange"] if bad else P["accent"])
    # 왼쪽 축: 위로 갈수록 엄격
    ytop = y0 + 3 * (rh + gap) + rh / 2
    ybot = y0 + rh / 2
    d.arrow(2.6, ybot - 2.5, 2.6, ytop + 2.5, color=P["dim"], lw=1.6, style="<|-|>")
    for yc, head, l1, l2 in ((ytop, "엄격", "막는 현상 많음", "동시 처리 적음"),
                             (ybot, "느슨", "막는 현상 적음", "동시 처리 많음")):
        d.text(4.4, yc + 2.6, head, size=10.5, color=P["dim"], weight="bold", ha="left")
        d.text(4.4, yc - 0.2, l1, size=8.8, color=P["dim"], ha="left")
        d.text(4.4, yc - 2.8, l2, size=8.8, color=P["dim"], ha="left")

diagram("19-isolation-levels", draw, w=12, h=5.6, xmax=100, ymax=50)
