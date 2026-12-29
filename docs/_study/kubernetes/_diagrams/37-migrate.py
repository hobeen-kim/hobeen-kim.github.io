"""37장 5절: 새 문을 옆에 세워 두고 DNS로 손님을 옮긴다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 19, 13, 9, P["gray"])
    d.text(7.5, 23.5, "손님", size=10.5)
    d.box(22, 18, 17, 11, P["green"])
    d.text(30.5, 23.5, "DNS\nfarm.saessak.example", size=8.8)
    d.arrow(14.4, 23.5, 21.6, 23.5)

    d.box(52, 32, 22, 11, P["gray"])
    d.text(63, 37.5, "옛 문\n(인그레스)", size=10)
    d.box(52, 4, 22, 11, P["green"], ec=P["accent"], lw=2)
    d.text(63, 9.5, "새 문\n(게이트웨이, 라우트)", size=10)
    d.arrow(39.4, 26.5, 51.6, 36, ls="--", color=P["dim"])
    d.text(43.5, 34.4, "바꾸기 전", size=9, color=P["dim"], ha="right")
    d.arrow(39.4, 20.5, 51.6, 11)
    d.text(43.5, 12.8, "바꾼 뒤", size=9, color=P["dim"], ha="right")

    d.box(84, 12, 15, 23, P["chip"])
    for y, name in ((24.5, "farm-web\n파드"), (14, "farm-api\n파드")):
        d.box(86, y, 11, 8.5, P["blue"])
        d.text(91.5, y + 4.25, name, size=9.5)
    d.arrow(74.4, 36, 83.6, 28.5, ls="--", color=P["dim"])
    d.arrow(74.4, 11, 83.6, 18.5)

    d.box(1, 2, 13, 9, P["gray"])
    d.text(7.5, 6.5, "소라", size=10.5)
    d.arrow(14.4, 6, 51.6, 6, color=P["violet"])
    d.text(33, 3.4, "curl --resolve로 먼저 시험", size=9, color=P["dim"])


diagram("37-migrate", draw, w=11.5, h=5.2, ymax=46)
