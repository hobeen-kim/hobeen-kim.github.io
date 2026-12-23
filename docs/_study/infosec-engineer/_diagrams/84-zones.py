"""CH84 4절 세 겹의 보호구역과 문마다 들어가는 방법 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 43
DOOR = (8.2, 12.2)   # 벽에 문이 뚫린 높이


def draw(d):
    P, ax = d.P, d.ax

    def zone(x, y, w, h, color, name, lw, ec):
        d.box(x, y, w, h, P[color], ec=ec, lw=lw)
        d.text(x + 1.8, y + h - 2.6, name, size=SIZE + 1, weight="bold", ha="left")

    zone(13, 1.4, 85.6, 40, "chip", "접견구역", 1.4, P["edge"])
    zone(38, 4.0, 58.4, 31.6, "gray", "제한구역", 1.8, P["edge"])
    zone(67, 6.6, 27.2, 23.2, "purple", "통제구역", 2.4, P["accent"])

    def room(x, y, w, name):
        d.box(x, y, w, 5.0, P["bg"], lw=1.1)
        d.text(x + w / 2, y + 2.5, name, size=SIZE - 0.3)

    room(16, 27.0, 19, "안내대")
    room(16, 20.6, 19, "상담실")
    room(41, 20.6, 22.6, "사무실")
    room(69.4, 19.2, 22.4, "서버실, 통신장비실")
    room(69.4, 13.0, 22.4, "회원 서류 문서고")

    # 문과 들어가는 방법
    mid = sum(DOOR) / 2
    for wall, inside in ((13, "chip"), (38, "gray"), (67, "purple")):
        ax.plot([wall, wall], DOOR, color=P[inside], lw=4.5, zorder=3, solid_capstyle="butt")
        for y in DOOR:
            ax.plot([wall - 0.9, wall + 0.9], [y, y], color=P["edge"], lw=1.6, zorder=4)
    for start, end in ((1.6, 18.0), (21.6, 43.0), (47.0, 72.0)):
        d.arrow(start, mid, end, mid, lw=2.2)
    d.text(6.6, 13.0, "누구나", size=SIZE)
    d.text(29.0, 13.0, "직원 카드", size=SIZE)
    d.text(56.2, 14.4, "정해진 사람만\n한 번 더 확인", size=SIZE)


diagram("84-zones", draw, w=9.6, h=YMAX * 0.104, ymax=YMAX)
