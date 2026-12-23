"""CH37 2절 짧은 이름과 긴 이름을 name[16]에 복사했을 때 스택에 남는 것 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 46
LONG = "greenhouse-3-tomato-team-morning"
assert len(LONG) == 16 + 8 + 8
CELLS = [LONG[24:32], LONG[16:24], LONG[:16]]
# (칸의 이름, 크기, 아래쪽 y, 높이)
ROWS = [
    ("돌아갈 주소", "8바이트", 28.6, 7.6),
    ("저장한 프레임 포인터", "8바이트", 20.6, 7.6),
    ("name[16]", "16바이트", 7.0, 13.2),
]
W = 30


def draw(d):
    P = d.P
    for name, size, y, h in ROWS:
        d.text(12, y + h / 2 + 1.1, name, size=SIZE)
        d.text(12, y + h / 2 - 1.5, size, size=SIZE - 2, color=P["dim"])

    left = ["main의 다음 줄", "main의 기준점", "junho\n(나머지는 그대로)"]
    for x, title, cells in ((26, "junho", left), (64, LONG, CELLS)):
        d.text(x + W / 2, 42.4, title, size=SIZE)
        for i, (cell, (_, _, y, h)) in enumerate(zip(cells, ROWS)):
            spoiled = cells is CELLS and i < 2
            d.box(x, y, W, h, P["brown" if spoiled else "blue"],
                  ec=P["orange"] if spoiled else None, lw=2.4 if spoiled else 1.4)
            d.text(x + W / 2, y + h / 2, cell, size=SIZE)

    # 글자를 쓰는 방향
    d.arrow(60, 8.0, 60, 36.0, color=P["orange"], lw=2.2)
    d.text(60, 4.0, "쓰는 방향", size=SIZE - 1, color=P["orange"])
    d.text(97.6, 38.6, "높은 주소", size=SIZE - 2, color=P["dim"], ha="right")
    d.text(97.6, 4.0, "낮은 주소", size=SIZE - 2, color=P["dim"], ha="right")


diagram("37-overflow", draw, w=11, h=YMAX * 0.11, ymax=YMAX)
