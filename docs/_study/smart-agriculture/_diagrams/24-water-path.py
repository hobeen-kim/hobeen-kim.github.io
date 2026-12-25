"""24장 1절: 양액이 지나는 길. 점선은 배액을 되돌려 쓰는 순환식의 길이다."""
from _common import diagram


def draw(d):
    P = d.P

    def node(x, y, w, h, label, color, size=11):
        d.box(x, y, w, h, P[color])
        d.text(x + w / 2, y + h / 2, label, size=size)

    # 들어가는 길
    node(2, 26, 12, 8, "지하수", "chip")
    for i, name in enumerate(("A통\n(칼슘)", "B통\n(인산, 황산)", "산통")):
        node(17 + i * 9.6, 40.5, 8.8, 7, name, "chip", size=9)
        d.arrow(21.4 + i * 9.6, 40.3, 25 + i * 6, 34.4, lw=1.5)
    node(22, 26, 18, 8, "양액기\n(섞는 기계)", "brown")
    node(54, 26, 13, 8, "점적 호스", "brown")
    node(74, 24, 23, 12, "침대\n(배지와 뿌리)", "green", size=12)
    d.arrow(14.3, 30, 21.7, 30)
    d.arrow(40.3, 30, 53.7, 30)
    d.arrow(67.3, 30, 73.7, 30)
    node(43.4, 33.6, 9, 4.8, "EC, pH", "blue", size=10)
    d.arrow(47.9, 33.4, 47.9, 30.5, lw=1.4, color=P["dim"])
    d.text(70.5, 33.4, "급액\n200 mL", size=10.5, color=P["dim"])

    # 나오는 길
    node(79, 9.5, 13, 7, "홈통", "chip")
    d.arrow(85.5, 23.7, 85.5, 16.8)
    d.text(92.6, 20.3, "배액 40 mL", size=10.5, color=P["dim"], ha="center")
    node(79, 0.8, 13, 5.2, "배수구", "gray")
    d.arrow(85.5, 9.3, 85.5, 6.2)
    node(68, 17.4, 9, 5, "EC, 양", "blue", size=10)
    d.path([(72.5, 17.2), (72.5, 14.6), (78.6, 14.6)], color=P["dim"], lw=1.4)

    # 되돌려 쓰는 길
    node(56, 9.5, 13, 7, "배액통", "chip")
    node(38, 9.5, 13, 7, "살균", "brown")
    d.arrow(78.7, 12, 69.3, 12, ls="--", color=P["violet"])
    d.arrow(55.7, 13, 51.3, 13, ls="--", color=P["violet"])
    d.path([(38, 13), (31, 13), (31, 25.6)], ls="--", color=P["violet"])
    d.text(26.2, 10.2, "맹물로 묽혀\n되돌린다", size=10, color=P["violet"])


diagram("24-water-path", draw, w=12, h=6, xmax=100, ymax=50)
