"""35장 2절과 3절: 이메일로 한 명을 찾을 때 거치는 페이지. MySQL은 두 인덱스를 차례로 내려가고, PostgreSQL은 인덱스 하나와 힙을 거친다."""
from _common import diagram, badge

W, H = 19, 5.2
YS = (37, 28, 19)                 # 루트, 브랜치, 리프의 아래쪽


def tree(d, x, title, leaf, on=True, leaf_color="green", start=1):
    P = d.P
    d.text(x + W / 2, 45.6, title, size=10.5, color=None if on else P["dim"])
    for i, (y, s) in enumerate(zip(YS, ("루트", "브랜치", leaf))):
        fc = P[leaf_color] if i == 2 else P["green"]
        d.box(x, y, W, H, fc if on else P["bg"], ec=P["accent"] if on else None, lw=2.2 if on else 1.0)
        d.text(x + W / 2, y + H / 2, s, size=10, color=None if on else P["dim"])
        if on:
            badge(d, x, y + H / 2, start + i)
    for y in YS[:2]:
        d.arrow(x + W / 2, y - 0.1, x + W / 2, y - 3.5, color=None if on else P["edge"], lw=2.0 if on else 1.2)


def draw(d):
    P = d.P
    d.text(25, 51, "MySQL(InnoDB)", size=12)
    tree(d, 2, "이메일 인덱스", "user12345\n12345")
    tree(d, 31, "회원 테이블(PRIMARY)", "12345번의 행", leaf_color="blue", start=4)
    d.path([(21.3, 21.6), (26, 21.6), (26, 39.6), (30.6, 39.6)], lw=2.2)

    d.ax.plot([55, 55], [1, 53], color=P["edge"], lw=1.0, ls=(0, (4, 4)))

    d.text(83, 51, "PostgreSQL", size=12)
    tree(d, 60, "이메일 인덱스", "user12345\n(140,8)")
    tree(d, 87, "기본 키 인덱스", "12345\n(140,8)", on=False)
    d.box(60, 2, 46, 8.6, P["blue"], ec=P["accent"], lw=2.2)
    d.text(83, 6.3, "힙: 140번 페이지의 8번째 행", size=10.5)
    badge(d, 60, 6.3, 4)
    d.arrow(69.5, 18.7, 76, 11, lw=2.2)
    d.arrow(96.5, 18.7, 90, 11, color=P["edge"], lw=1.2)


diagram("35-two-trips", draw, w=10.8, h=5.35, xmax=108, ymax=53.5)
