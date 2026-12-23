"""CH59 3절 content의 위치 옵션 넷을 페이로드 한 줄에 댄 두 개의 자 (light/dark PNG)."""
import matplotlib.pyplot as plt

from _common import diagram

PAYLOAD = "GET /admin/login HTTP/1.1"
FOUND = "/admin"
START = PAYLOAD.index(FOUND)
LEFT, CELL = 11.6, 3.5
W, H, YMAX = 12, 4.2, 38.4


def draw(d):
    P, ax = d.P, d.ax

    def at(i):
        return LEFT + CELL * i

    # 글자 칸과 번호
    for i, ch in enumerate(PAYLOAD):
        hot = START <= i < START + len(FOUND)
        ax.add_patch(plt.Rectangle((at(i), 27.6), CELL, 5.8, facecolor=P["blue" if hot else "chip"],
                                   edgecolor=P["accent" if hot else "edge"], lw=2.2 if hot else 1.1, zorder=4 if hot else 3))
        d.text(at(i) + CELL / 2, 30.4, "빈칸" if ch == " " else ch, size=8 if ch == " " else 12.5,
               color=P["dim"] if ch == " " else P["text"])
        d.text(at(i) + CELL / 2, 36.0, str(i), size=9, color=P["dim"])
    d.text(LEFT - 1.0, 36.0, "번호", size=10, color=P["dim"], ha="right")
    d.text(LEFT - 1.0, 30.4, "페이로드", size=10, color=P["dim"], ha="right")

    def ruler(y, name, zero, skip, look, first, second):
        """zero에서 skip칸을 건너뛰고 look칸을 보는 자."""
        d.text(LEFT - 1.0, y + 1.9, name, size=10, color=P["text"], ha="right")
        ax.add_patch(plt.Rectangle((at(zero), y), CELL * skip, 3.8, facecolor=P["gray"], edgecolor=P["edge"], lw=1.2, zorder=3))
        ax.add_patch(plt.Rectangle((at(zero + skip), y), CELL * look, 3.8, facecolor=P["green"], edgecolor=P["accent"],
                                   lw=2.2, zorder=4))
        ax.plot([at(zero)] * 2, [y + 3.8, 27.4], color=P["accent"], lw=1.6, ls=(0, (3, 3)), zorder=2)
        for i in range(zero + 1, zero + skip + look):
            if i == zero + skip:
                continue
            ax.plot([at(i)] * 2, [y, y + 1.0], color=P["edge"], lw=1.0, zorder=5)
        d.text(at(zero + skip) + CELL * look / 2, y + 2.1, second, size=11.5)
        if skip * CELL > 9:
            d.text(at(zero) + CELL * skip / 2, y + 2.1, first, size=11.5)
        else:
            d.text(at(zero) + CELL * skip / 2, y - 2.0, first, size=11.5)

    ruler(18.0, "처음부터", 0, START, len(FOUND), f"offset:{START}", f"depth:{len(FOUND)}")
    end = PAYLOAD.index("GET") + 3
    ruler(6.8, "GET 다음부터", end, START - end, len(FOUND), f"distance:{START - end}", f"within:{len(FOUND)}")


diagram("59-content-ruler", draw, w=W, h=H, ymax=YMAX)
