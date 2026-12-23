"""CH86 5절 위험 처리 방법을 고르는 차례 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 34
QW, QH, GAP = 22.0, 10.0, 8.6
QS = ["위험도가 선을\n넘는가?", "비용에 맞게\n줄일 대책이 있는가?", "보험이나 위탁으로\n넘길 수 있는가?"]
# (처리 방법, 하는 일, 어느 물음에서, 화살표의 말)
ENDS = [("수용", "까닭을 적고\n승인받아 둔다", "아니요"), ("감소", "대책을 세운다", "예"), ("전가", "부담을 나눈다", "예"),
        ("회피", "그 일을 그만둔다", "아니요")]


def draw(d):
    P = d.P

    def x(i):
        return 1.0 + i * (QW + GAP)

    for i, q in enumerate(QS):
        d.box(x(i), 21.0, QW, QH, P["chip"], ec=P["accent"], lw=1.8)
        d.text(x(i) + QW / 2, 26.0, q, size=SIZE)
    for i, word in ((0, "예"), (1, "아니요")):
        d.arrow(x(i) + QW + 0.4, 26.0, x(i + 1) - 0.4, 26.0)
        d.text(x(i) + QW + GAP / 2, 28.0, word, size=SIZE - 1, color=P["dim"])

    centers = [x(0) + QW / 2, x(1) + QW / 2, x(2) + 7.0, x(2) + QW + 7.0]
    widths = [QW, QW, 14.0, 14.0]
    for (name, what, word), cx, w in zip(ENDS, centers, widths):
        d.box(cx - w / 2, 2.0, w, 10.6, P["blue"])
        d.text(cx, 9.8, name, size=SIZE + 1, weight="bold")
        d.text(cx, 5.4, what, size=SIZE - 0.5)
    for cx, word in ((centers[0], "아니요"), (centers[1], "예"), (centers[2], "예")):
        d.arrow(cx, 20.6, cx, 13.0)
        d.text(cx + 1.0, 16.8, word, size=SIZE - 1, color=P["dim"], ha="left")
    d.path([(x(2) + QW + 0.2, 26.0), (centers[3], 26.0), (centers[3], 13.0)])
    d.text(centers[3] + 1.0, 16.8, "아니요", size=SIZE - 1, color=P["dim"], ha="left")


diagram("86-treatment-flow", draw, w=10.4, h=YMAX * 0.108, ymax=YMAX)
