"""CH42 5절 허브, 스위치, 라우터가 나누는 충돌 영역과 브로드캐스트 영역 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram

W, YMAX = 12, 41.3
PC_Y, DEV_Y, TOP_Y = 13.2, 25.6, 37.6


def draw(d):
    P, ax = d.P, d.ax

    def zone(x1, y1, x2, y2, kind):
        hit = kind == "hit"
        ax.add_patch(FancyBboxPatch((x1, y1), x2 - x1, y2 - y1, boxstyle="round,pad=0.02,rounding_size=0.9", facecolor="none",
                                    edgecolor=P["orange" if hit else "accent"], lw=1.8 if hit else 2.4,
                                    ls=(0, (4, 2.5)) if hit else "-", zorder=3))

    def node(x, y, name, w, color):
        d.box(x - w / 2, y - 2.1, w, 4.2, P[color])
        ax.patches[-1].set_zorder(4)
        d.text(x, y, name, size=11.5)

    def pc(x, own):
        """PC 하나와 위의 장비까지 곧게 올라가는 선. own이면 그 선이 혼자 충돌 영역이다."""
        ax.plot([x, x], [PC_Y, DEV_Y], color=P["edge"], lw=1.8, zorder=2)
        node(x, PC_Y, "PC", 4.4, "gray")
        if own:
            zone(x - 2.8, PC_Y - 2.8, x + 2.8, DEV_Y - 2.6, "hit")

    def count(cx, hit, cast):
        d.text(cx, 4.2, f"충돌 영역 {hit}", size=12, color=P["orange"], weight="bold")
        d.text(cx, 1.4, f"브로드캐스트 영역 {cast}", size=12, color=P["accent"], weight="bold")

    bottom, roof = PC_Y - 4.6, DEV_Y + 4.8

    # 허브: 넷이 한 충돌 영역
    cx = 14.8
    for dx in (-9, -3, 3, 9):
        pc(cx + dx, own=False)
    node(cx, DEV_Y, "허브", 23, "bg")
    zone(cx - 12.5, PC_Y - 3.0, cx + 12.5, DEV_Y + 3.2, "hit")
    zone(cx - 13.7, bottom, cx + 13.7, roof, "cast")
    count(cx, 1, 1)

    # 스위치: 선마다 충돌 영역
    cx = 45.7
    for dx in (-9.6, -3.2, 3.2, 9.6):
        pc(cx + dx, own=True)
    node(cx, DEV_Y, "스위치", 25, "bg")
    zone(cx - 13.9, bottom, cx + 13.9, roof, "cast")
    count(cx, 4, 1)

    # 라우터: 포트마다 브로드캐스트 영역
    cx = 80.6
    for side in (-1, 1):
        sx = cx + side * 9.2
        ax.plot([sx, sx], [DEV_Y, TOP_Y], color=P["edge"], lw=1.8, zorder=2)
        zone(sx - 2.0, DEV_Y + 2.6, sx + 2.0, TOP_Y - 3.8, "hit")
        for dx in (-3.6, 3.6):
            pc(sx + dx, own=True)
        node(sx, DEV_Y, "스위치", 13.4, "bg")
        zone(sx - 8.1, bottom, sx + 8.1, TOP_Y - 3.3, "cast")
    node(cx, TOP_Y, "라우터", 32, "bg")
    count(cx, 6, 2)


diagram("42-domains", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
