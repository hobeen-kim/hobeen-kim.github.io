"""CH32 1절 권한 문자열 열 글자를 8진수로 읽기 (light/dark PNG)."""
from _common import diagram

GROUPS = [("소유자(u)", "rwx"), ("그룹(g)", "r-x"), ("그 밖(o)", "--x")]
VALUES = (4, 2, 1)


def draw(d):
    P = d.P
    cell, y = 7.2, 22
    for label, yy in (("글자", y + 3.6), ("값", 17.2), ("8진수", 6.6)):
        d.text(6, yy, label, size=11, color=P["dim"])

    d.text(16.6, 34.4, "종류", size=11.5)
    d.box(13, y, cell, cell, P["chip"])
    d.text(16.6, y + 3.6, "-", size=17)
    d.text(16.6, 17.2, "보통 파일", size=9.5, color=P["dim"])

    for i, (name, perm) in enumerate(GROUPS):
        x0 = 26 + i * 25.4
        mid = x0 + cell * 1.5
        d.text(mid, 34.4, name, size=11.5)
        total = 0
        for k, ch in enumerate(perm):
            on = ch != "-"
            total += VALUES[k] if on else 0
            d.box(x0 + k * cell, y, cell, cell, P["blue"] if on else P["chip"])
            d.text(x0 + (k + 0.5) * cell, y + 3.6, ch, size=17)
            d.text(x0 + (k + 0.5) * cell, 17.2, str(VALUES[k] if on else 0), size=13,
                   color=P["text"] if on else P["dim"])
            if k < 2:
                d.text(x0 + (k + 1) * cell, 17.2, "+", size=11, color=P["dim"])
        d.arrow(mid, 14.6, mid, 11.2, lw=1.6)
        d.box(mid - 5, 3, 10, 7.2, P["blue"], ec=P["accent"], lw=2.2)
        d.text(mid, 6.6, str(total), size=18)


diagram("32-permission-bits", draw, w=10.5, h=4, ymax=38)
