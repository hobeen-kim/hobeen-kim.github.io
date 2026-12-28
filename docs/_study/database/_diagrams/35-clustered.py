"""35장 1절: 12345번을 찾아 회원 테이블의 루트, 브랜치, 리프로 내려간다. 리프에 행이 통째로 있다. 값은 데이터 파일에서 읽은 것이다."""
from _common import diagram

CW, CH, GAP = 9.6, 4.6, 3.6
COLS = (("id", 8.5), ("name", 13.5), ("region", 8.5), ("email", 28.5), ("joined_on", 13.5))
ROWS = [
    ("12217", "농장012217", "제주", "user12217@customer.example", "2021-03-01"),
    ("…",) * 5,
    ("12344", "농장012344", "경북", "user12344@customer.example", "2021-03-02"),
    ("12345", "농장012345", "충남", "user12345@customer.example", "2021-03-02"),
    ("12346", "농장012346", "전남", "user12346@customer.example", "2021-03-02"),
    ("…",) * 5,
    ("12412", "농장012412", "전북", "user12412@customer.example", "2021-03-02"),
]


def guide(d, x, y, cells, hot):
    """이정표가 든 페이지. 칸마다 가운데 x를 돌려준다."""
    P = d.P
    widths = [GAP if c == "…" else CW for c in cells]
    d.box(x - 0.7, y - 0.8, sum(widths) + 1.4, CH + 1.6, P["green"], ec=P["accent"], lw=2.4)
    mids, cx = [], x
    for i, (c, w) in enumerate(zip(cells, widths)):
        if c != "…":
            d.box(cx + 0.15, y, w - 0.3, CH, P["bg"], ec=P["accent"] if i == hot else None, lw=2.4 if i == hot else 0.8, r=0.02)
        d.text(cx + w / 2, y + CH / 2, c, size=9.5, color=P["dim"] if c == "…" else None)
        mids.append(cx + w / 2)
        cx += w
    return mids


def draw(d):
    P = d.P
    x0, rh, top = 17, 3.6, 31
    for y, name, n in ((54.3, "루트", "4번 페이지"), (41.3, "브랜치", "37번 페이지"), (17.4, "리프", "94번 페이지")):
        d.text(0.8, y + 1.3, name, size=11.5, ha="left")
        d.text(0.8, y - 1.9, n, size=9.5, ha="left", color=P["dim"])

    root = guide(d, 39, 52, ["1", "86111", "256470"], 0)
    branch = guide(d, 27, 39, ["1", "…", "12021", "12217", "12413", "…"], 3)

    width = sum(w for _, w in COLS)
    h = rh * (len(ROWS) + 1)
    d.box(x0 - 0.8, top - h - 0.8, width + 1.6, h + 1.6, P["blue"], ec=P["accent"], lw=2.4)
    y = top - rh
    for r, row in enumerate([tuple(n for n, _ in COLS)] + ROWS):
        cx, hot = x0, r == 4
        for (_, w), s in zip(COLS, row):
            if s != "…":
                d.box(cx + 0.12, y + 0.18, w - 0.24, rh - 0.36, P["gray"] if r == 0 else (P["accent"] if hot else P["bg"]), lw=0.7, r=0.01)
            d.text(cx + w / 2, y + rh / 2 - 0.05, s, size=9.5, color=P["bg"] if hot else (P["dim"] if s == "…" else None))
            cx += w
        y -= rh

    d.arrow(root[0], 51.1, branch[3] - 3, 44.6, lw=2.6)
    d.arrow(branch[3], 38.1, branch[3], 32.1, lw=2.6)


diagram("35-clustered", draw, w=9.4, h=5.95, xmax=91, ymax=58.8)
