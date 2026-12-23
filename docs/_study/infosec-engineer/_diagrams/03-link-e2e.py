"""CH3 4절 링크 암호화와 종단간 암호화: 선 위와 장비 안에서 헤더와 내용이 보이는지 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

W, YMAX = 10, 38.8
PERSON, DEVICE, SEG = 8.6, 15.6, 16.9      # 사람, 장비, 구간의 폭. 모두 더하면 99.1이다
CELL_W, CELL_H = 6.7, 5.0

# (이름, 세로 가운데, 선 위의 [헤더, 내용]이 보이는가, 장비 안의 [헤더, 내용]이 보이는가)
LANES = [("링크 암호화", 26.4, (False, False), (True, True)),
         ("종단간 암호화", 6.6, (True, False), (True, False))]


def draw(d):
    P, ax = d.P, d.ax

    def packet(cx, cy, seen, leak):
        """헤더와 내용 두 칸. 읽히면 초록, 암호문이면 파랑, 새는 칸은 주황 테두리."""
        for i, (name, open_) in enumerate(zip(("헤더", "내용"), seen)):
            hot = leak == i
            ax.add_patch(Rectangle(
                (cx - CELL_W + i * CELL_W, cy - CELL_H / 2), CELL_W, CELL_H,
                facecolor=P["green" if open_ else "blue"], edgecolor=P["orange" if hot else "edge"],
                lw=2.6 if hot else 1.2, zorder=7 if hot else 6))
            ax.text(cx - CELL_W / 2 + i * CELL_W, cy, name if open_ else "###", fontsize=10.5,
                    color=P["text"], ha="center", va="center", zorder=8)

    for name, cy, on_wire, in_device in LANES:
        d.text(0.6, cy + 10.4, name, size=12.5, ha="left", weight="bold")
        x = 0.4
        for i, who in enumerate(("민지", "장비 1", "장비 2", "준호")):
            person = who in ("민지", "준호")
            w = PERSON if person else DEVICE
            h = 6.4 if person else 12.6
            d.box(x, cy - h / 2 + (0 if person else 1.6), w, h, P["gray" if person else "chip"])
            if person:
                d.text(x + w / 2, cy, who, size=11.5)
            else:
                d.text(x + w / 2, cy + 5.3, who, size=11)
                packet(x + w / 2, cy, in_device, 1 if in_device[1] else None)
            x += w
            if i < 3:
                d.arrow(x + 0.2, cy, x + SEG - 0.1, cy, color=P["edge"], lw=1.6)
                packet(x + SEG / 2 - 0.5, cy, on_wire, 0 if on_wire[0] else None)
                x += SEG


diagram("03-link-e2e", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
