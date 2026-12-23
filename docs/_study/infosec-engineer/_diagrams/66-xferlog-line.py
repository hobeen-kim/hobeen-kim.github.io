"""CH66 4절 xferlog 한 줄의 칸 (light/dark PNG)."""
from _common import diagram

ROWS = [
    [("Tue Dec 22 16:35:56 2026", "끝난 시각", 27, False), ("1", "걸린\n시간(초)", 9, False),
     ("198.51.100.77", "상대 주소", 17, False), ("3407872", "바이트", 12, False),
     ("/home/minji/hail-photos.zip", "파일", 28, False)],
    [("b", "형식", 9, False), ("_", "특수\n동작", 9, False), ("i", "방향", 10, True),
     ("r", "접근\n방식", 10, True), ("minji", "사용자", 13, False), ("ftp", "서비스", 11, False),
     ("0", "인증\n방법", 9, False), ("*", "인증된\n사용자", 10, False), ("c", "끝난\n상태", 9, True)],
]


def draw(d):
    P = d.P
    no, top = 1, 34
    for row in ROWS:
        gap = 1.1
        x = (100 - sum(f[2] for f in row) - gap * (len(row) - 1)) / 2
        for value, label, w, key in row:
            d.text(x + w / 2, top - 1.2, str(no), size=10, color=P["dim"])
            d.box(x, top - 9.4, w, 6.6, P["blue"], ec=P["accent"] if key else None, lw=2.4 if key else 1.3)
            d.text(x + w / 2, top - 6.1, value, size=11.5)
            d.text(x + w / 2, top - 12.8, label, size=10.5)
            x += w + gap
            no += 1
        top -= 17.6


diagram("66-xferlog-line", draw, w=11, h=3.9, ymax=34.6)
