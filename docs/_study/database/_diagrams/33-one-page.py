"""33장 2절: 12345번 회원 하나가 필요해도 그 행이 든 94번 페이지가 통째로 메모리에 올라온다. 번호는 데이터 파일에서 읽은 것이다."""
from _common import diagram

ROW = 3.4


def page(d, x, y, w, title, rows, hot=(), on=False, size=9.5):
    """페이지 하나. rows를 위에서부터 한 줄씩 적는다. hot에 든 줄은 청록으로 칠한다."""
    P = d.P
    h = ROW * len(rows) + 1.6
    d.box(x, y, w, h, P["blue"], ec=P["accent"] if on else None, lw=2.6 if on else 1.2)
    d.text(x + w / 2, y + h + 1.7, title, size=9.5, color=P["dim"])
    for i, r in enumerate(rows):
        ry = y + h - 0.8 - ROW * (i + 1)
        if r != "…":
            d.box(x + 1, ry + 0.3, w - 2, ROW - 0.6, P["accent"] if i in hot else P["bg"], ec=P["edge"], lw=0.7, r=0.01)
        d.text(x + w / 2, ry + ROW / 2 - 0.05, r, size=size, color=P["bg"] if i in hot else (P["dim"] if r == "…" else None))
    return h


def draw(d):
    P = d.P
    d.box(1, 1.5, 69, 34, P["gray"])
    d.text(3, 33, "디스크의 member.ibd", size=11, ha="left")
    y = 5
    page(d, 4, y, 11.5, "5번", ["1", "2", "3", "…", "101"])
    d.text(18.4, 14, "…", size=15, color=P["dim"])
    page(d, 21.5, y, 11.5, "93번", ["12021", "12022", "…", "12215", "12216"])
    page(d, 36, y, 11.5, "94번", ["12217", "…", "12345", "…", "12412"], hot=(2,), on=True)
    page(d, 50.5, y, 11.5, "95번", ["12413", "12414", "…", "12607", "12608"])
    d.text(66, 14, "…", size=15, color=P["dim"])

    d.box(83, 1.5, 26, 34, P["chip"])
    d.text(85, 33, "메모리", size=11, ha="left")
    page(d, 87, y - 1.2, 18, "94번", ["12217", "…", "12344", "12345", "12346", "…", "12412"], hot=(3,), on=True, size=10)

    d.path([(41.7, 27.4), (41.7, 39), (96, 39), (96, 31.4)], lw=2.4)
    d.text(69, 41.3, "페이지 하나, 16KB", size=10.5)


diagram("33-one-page", draw, w=11, h=4.35, xmax=110, ymax=43.5)
