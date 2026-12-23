"""CH88 5절 RAID 단계마다 조각과 패리티가 놓이는 모양 (light/dark PNG)."""
from _common import diagram

SIZE = 10
YMAX = 60
CW, CH = 6.4, 4.6
# (이름, 한마디, 왼쪽, 아래, 줄마다의 칸). P와 Q는 패리티
PANELS = [
    ("RAID 0", "나눠 쓰기", 3.0, 33.0, ["A1 A2 A3 A4", "B1 B2 B3 B4", "C1 C2 C3 C4", "D1 D2 D3 D4"]),
    ("RAID 1", "똑같이 쓰기", 42.0, 33.0, ["A1 A1", "A2 A2", "A3 A3", "A4 A4"]),
    ("RAID 1+0", "미러에 나눠 쓰기", 68.0, 33.0, ["A1 A1 A2 A2", "B1 B1 B2 B2", "C1 C1 C2 C2", "D1 D1 D2 D2"]),
    ("RAID 5", "패리티 하나를 나눠 두기", 18.0, 2.0, ["A1 A2 A3 P", "B1 B2 P B3", "C1 P C2 C3", "P D1 D2 D3"]),
    ("RAID 6", "패리티 둘을 나눠 두기", 56.0, 2.0, ["A1 A2 P Q", "B1 P Q B2", "P Q C1 C2", "Q D1 D2 P"]),
]


def draw(d):
    P = d.P
    for name, what, x, y, rows in PANELS:
        n = len(rows[0].split())
        w = n * (CW + 0.8) - 0.8
        d.text(x + w / 2, y + 25.4, name, size=SIZE + 1.5, weight="bold")
        d.text(x + w / 2, y + 22.6, what, size=SIZE, color=P["dim"])
        for c in range(n):
            cx = x + c * (CW + 0.8)
            d.box(cx - 0.25, y - 0.3, CW + 0.5, len(rows) * CH + 0.9, P["chip"], r=0.01)
        for r, row in enumerate(rows):
            for c, cell in enumerate(row.split()):
                cx, cy = x + c * (CW + 0.8), y + (len(rows) - 1 - r) * CH + 0.3
                parity = cell in "PQ"
                d.box(cx + 0.3, cy + 0.25, CW - 0.6, CH - 0.5, P["purple" if parity else "blue"],
                      ec=P["accent"] if parity else None, lw=2.0 if parity else 1.0, r=0.01)
                d.text(cx + CW / 2, cy + CH / 2, cell, size=SIZE)


diagram("88-raid-levels", draw, w=10.0, h=YMAX * 0.1, ymax=YMAX)
