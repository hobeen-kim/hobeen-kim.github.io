"""66장 3절: 밤마다 어제 주문만 옮기면, 이미 옮긴 주문이 나중에 취소된 것을 창고가 모르는 시간표."""
from _common import diagram


def draw(d):
    P = d.P
    y1, y2 = 21, 6

    d.text(15, y1 + 3, "주문 데이터베이스", size=10.5, ha="right")
    d.text(15, y2 + 3, "매출 창고", size=10.5, ha="right")
    for y in (y1, y2):
        d.ax.plot([17, 99], [y - 1.4] * 2, color=P["edge"], lw=0.8, ls=":", zorder=1)
    for x, s in ((26, "8월 19일"), (46, "20일 새벽"), (64, "21일"), (82, "22일 새벽")):
        d.text(x, 32.2, s, size=10, color=P["dim"])

    def item(x, y, w, label, fill, ec=None):
        d.box(x - w / 2, y, w, 6.4, P[fill], ec=ec, lw=2.0 if ec else 1.4)
        d.text(x, y + 3.1, label, size=10)

    item(26, y1, 17, "20409번 주문\n200,000원", "blue")
    item(64, y1, 15, "20409번 취소", "blue", ec=P["orange"])
    item(46, y2, 17, "19일 치를 옮긴다\n200,000원", "blue")
    item(82, y2, 17, "21일 치만 옮긴다\n바뀐 것 없음", "blue")
    d.arrow(31, y1 - 0.6, 41, y2 + 7.0)
    d.arrow(66, y1 - 0.6, 78, y2 + 7.0, color=P["orange"], ls="--")
    d.text(75.6, 17.0, "전해지지 않는다", size=9.5, color=P["orange"], ha="left")
    d.text(97.6, y1 + 3.0, "8월 매출\n90,000", size=10, ha="center")
    d.text(97.6, y2 + 3.0, "8월 매출\n290,000", size=10, ha="center", color=P["orange"])


diagram("66-late-cancel", draw, w=10.5, h=3.6, xmax=103, ymax=34.5)
