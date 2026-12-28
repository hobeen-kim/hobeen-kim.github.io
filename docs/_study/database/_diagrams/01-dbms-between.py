"""1장 3절: 사람과 프로그램은 DBMS에 부탁하고, 데이터베이스에는 DBMS만 손을 대는 모습 (light/dark PNG)."""
from _common import diagram

ASKERS = ["소라", "배송 담당", "송장 프로그램", "모종 가게 사이트"]
TABLES = ["회원", "상품", "주문"]


def draw(d):
    P = d.P
    top, h, gap = 33.0, 5.4, 2.4
    mid = top - (h * 4 + gap * 3) / 2

    # 가운데의 DBMS
    d.box(45, mid - 9.5, 17, 19, P["purple"])
    d.text(53.5, mid + 1.2, "DBMS", size=13)
    d.text(53.5, mid - 2.4, "(MySQL, PostgreSQL)", size=8.5)

    # 부탁하는 쪽
    for i, name in enumerate(ASKERS):
        y = top - h - (h + gap) * i
        d.box(2, y, 19, h, P["gray"])
        d.text(11.5, y + h / 2, name, size=10.5)
        d.arrow(21.6, y + h / 2, 44.4, mid + (1.5 - i) * 3.6, style="<|-|>", lw=1.5)
    d.text(33, top + 0.6, "부탁(SQL)과 답", size=9.5, color=P["dim"])

    # 데이터베이스
    d.box(74, mid - 14.4, 24, 28.8, P["chip"])
    d.text(86, mid + 11.6, "데이터베이스", size=11)
    for i, name in enumerate(TABLES):
        y = mid + 3.6 - 7.4 * i
        d.box(78, y, 16, 5.2, P["blue"])
        d.text(86, y + 2.6, name, size=10.5)
    d.arrow(62.6, mid, 73.4, mid, style="<|-|>", lw=2.2)
    d.text(68, mid + 2.2, "DBMS만\n손댄다", size=9.5, color=P["dim"], va="bottom")


diagram("01-dbms-between", draw, w=10, h=3.7, xmax=100, ymax=37)
