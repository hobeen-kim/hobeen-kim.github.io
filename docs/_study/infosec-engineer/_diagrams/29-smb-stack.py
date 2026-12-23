"""CH29 2절 SMB를 나르던 세 가지 길과 포트 (light/dark PNG)."""
from _common import diagram

COLS = [
    (31, "아주 옛날", "NetBIOS", "NetBEUI", "랜 하나 안에서만", False),
    (57, "그다음", "NetBIOS", "UDP 137, 138\nTCP 139", "라우터를 넘는다", False),
    (83, "윈도우 2000부터", None, "TCP 445", "라우터를 넘는다", True),
]


def draw(d):
    P = d.P
    for y, s in ((36, "파일 공유"), (26, "이름과 세션"), (14, "나르는 것"), (4, "닿는 범위")):
        d.text(8, y, s, size=11, color=P["dim"])
    for x, head, mid, low, reach, now in COLS:
        d.text(x, 43.4, head, size=11.5, color=P["dim"])
        d.box(x - 11, 32.5, 22, 7, P["green"])
        d.text(x, 36, "SMB", size=12)
        if mid:
            d.box(x - 11, 22.5, 22, 7, P["gray"])
            d.text(x, 26, mid, size=11)
            d.arrow(x, 32.2, x, 29.8)
            d.arrow(x, 22.2, x, 18.8)
        else:
            d.arrow(x, 32.2, x, 18.8)
        d.box(x - 11, 9.5, 22, 9, P["blue"], ec=P["accent"] if now else None, lw=2.4 if now else 1.4)
        d.text(x, 14, low, size=11)
        d.text(x, 4, reach, size=10.5)


diagram("29-smb-stack", draw, w=10, h=4.6, ymax=46)
