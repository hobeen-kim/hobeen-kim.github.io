"""CH88 3절 복구 사이트 넷이 갖춰 둔 것 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 43
LEFT, W, GAP = 16.0, 18.6, 2.0
ROWS = ["장소와 전기", "장비", "자료", "평소에 하는 일"]
SITES = [
    ("콜드", ["있다", "", "백업만", ""]),
    ("웜", ["있다", "중요한 것만", "몇 시간 ~ 하루마다", ""]),
    ("핫", ["있다", "모두", "실시간", "대기"]),
    ("미러", ["있다", "모두", "실시간", "함께 운영"]),
]


def draw(d):
    P = d.P
    rh = 6.4
    top = 36.0
    for r, name in enumerate(ROWS):
        y = top - (r + 1) * (rh + 0.8)
        d.text(1.0, y + rh / 2, name, size=SIZE, weight="bold", ha="left")
        for i, (_, cells) in enumerate(SITES):
            x = LEFT + i * (W + GAP)
            have = bool(cells[r])
            partial = cells[r] in ("중요한 것만", "백업만", "몇 시간 ~ 하루마다")
            d.box(x, y, W, rh, P["gray" if partial else "green"] if have else P["bg"], r=0.01)
            d.text(x + W / 2, y + rh / 2, cells[r] if have else "없다", size=SIZE, color=None if have else P["dim"])
    for i, (name, _) in enumerate(SITES):
        d.text(LEFT + i * (W + GAP) + W / 2, 39.0, f"{name} 사이트", size=SIZE + 1, weight="bold")
    d.arrow(LEFT, 3.4, LEFT + 4 * W + 3 * GAP, 3.4, lw=2.2)
    d.ax.text(LEFT + 2 * W + 1.5 * GAP, 3.4, "빨리 되살아나고, 비싸진다", fontsize=SIZE, color=P["accent"], ha="center",
              va="center", zorder=6, bbox=dict(boxstyle="square,pad=0.35", fc=P["bg"], ec="none"))


diagram("88-recovery-sites", draw, w=10.4, h=YMAX * 0.104, ymax=YMAX)
