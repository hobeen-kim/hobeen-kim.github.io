"""58장 3절: 새 서버에 덤프를 넣고, 로그를 사고 앞까지 따라 하고, 잃은 행만 원래 서버로 옮긴다 (light/dark PNG)."""
from _common import badge, diagram


def draw(d):
    P = d.P
    for x, name, sub in ((3, "shop-mysql", "사고 난 서버"), (62, "shop-restore", "새로 띄운 서버")):
        d.box(x, 3.0, 35, 21.0, P["purple"])
        d.text(x + 2.0, 21.4, f"{name} ({sub})", size=10.5, ha="left")
    d.box(6, 13.0, 15, 5.2, P["brown"])
    d.text(13.5, 15.6, "바이너리 로그", size=10)
    d.box(6, 5.0, 15, 5.2, P["blue"])
    d.text(13.5, 7.6, "회원 1\n(솔숲농장)", size=9.5)
    d.box(76, 9.0, 18, 5.2, P["blue"], ec=P["accent"], lw=2.0)
    d.text(85, 11.6, "회원 7", size=10.5)

    d.box(41, 27.2, 18, 4.6, P["green"])
    d.text(50, 29.5, "새벽의 덤프", size=10)
    d.path([(59.4, 29.5), (85, 29.5), (85, 14.6)], color=P["accent"])
    badge(d, 64.5, 29.5, 1)
    d.path([(21.4, 15.6), (70, 15.6), (70, 12.8), (75.6, 12.8)], color=P["accent"])
    badge(d, 24.8, 15.6, 2)
    d.text(50, 17.4, "사고 앞까지 따라 한다", size=10)
    d.path([(75.6, 10.2), (70, 10.2), (70, 7.6), (21.4, 7.6)], color=P["accent"])
    badge(d, 72.6, 10.2, 3)
    d.text(50, 9.4, "회원의 행만 옮긴다", size=10)


diagram("58-two-servers", draw, w=10, h=3.3, xmax=100, ymax=33)
