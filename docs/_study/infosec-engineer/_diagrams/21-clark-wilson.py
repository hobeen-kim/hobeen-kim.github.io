"""CH21 4절 클락-윌슨: 사람은 절차(TP)를 거쳐야만 자료(CDI)를 고친다 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 50
H = 10.0
Y = 24.0


def draw(d):
    P, ax = d.P, d.ax

    def node(x, w, s, color, y=Y, ec=None):
        d.box(x, y, w, H, P[color], ec=P[ec] if ec else None, lw=2.4 if ec else 1.4)
        d.text(x + w / 2, y + H / 2, s, size=SIZE)

    node(1.5, 13, "사용자", "gray")
    node(23.0, 18, "화면에 친 수량\nUDI", "chip", ec="orange")
    node(49.5, 18, "주문 변경 절차\nTP", "blue", ec="accent")
    node(79.5, 19, "주문과 재고\nCDI", "green")
    node(79.5, 19, "합계 맞춰 보기\nIVP", "purple", y=2.0)

    mid = Y + H / 2
    d.arrow(15.0, mid, 22.6, mid)
    d.arrow(41.4, mid, 49.1, mid)
    d.arrow(67.9, mid, 79.1, mid)
    d.text(73.4, mid + 2.2, "맞으면", size=SIZE - 0.5, color=P["accent"])

    # 틀리면 거절
    d.path([(58.5, Y - 0.3), (58.5, 14.0), (8.0, 14.0), (8.0, Y - 0.5)], color=P["dim"], ls="--")
    ax.text(33.0, 14.0, "틀리면 거절", fontsize=SIZE - 0.5, color=P["dim"], ha="center", va="center", zorder=6,
            bbox=dict(boxstyle="square,pad=0.25", fc=P["bg"], ec="none"))

    # 절차를 건너뛰는 길
    d.path([(8.0, Y + H + 0.3), (8.0, 44.0), (89.0, 44.0), (89.0, 38.6)], color=P["orange"], ls="--")
    ax.plot([84.6, 93.4], [37.2, 37.2], color=P["accent"], lw=4.2, solid_capstyle="round", zorder=5)
    ax.text(48.5, 44.0, "직접 고치기 금지", fontsize=SIZE - 0.5, color=P["orange"], ha="center", va="center", zorder=6,
            bbox=dict(boxstyle="square,pad=0.25", fc=P["bg"], ec="none"))

    d.arrow(89.0, 12.4, 89.0, Y - 0.4)
    d.text(87.6, 18.0, "바른 상태인지 확인", size=SIZE - 0.5, color=P["accent"], ha="right")


diagram("21-clark-wilson", draw, w=10, h=YMAX * 0.1, ymax=YMAX)
