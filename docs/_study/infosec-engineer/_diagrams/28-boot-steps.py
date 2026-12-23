"""CH28 1절 윈도우가 켜지는 차례. 윗줄은 지금, 아랫줄은 XP와 2003까지 (light/dark PNG)."""
from _common import diagram

HEADS = ["자기 점검", "부팅할 곳 찾기", "윈도우 고르기", "커널 올릴 준비", "커널", "로그인 준비"]
NOW = ["POST", "MBR\n또는 UEFI", "bootmgr\n(목록은 BCD)", "winload", "ntoskrnl.exe", "smss.exe\nwinlogon.exe"]
OLD = ["POST\nCMOS", "MBR", "NTLDR\n(목록은 boot.ini)", "NTDETECT.COM", "ntoskrnl.exe", "smss.exe\nwinlogon.exe"]
LEFT, W, GAP = 10.5, 12.6, 2.4


def draw(d):
    P = d.P
    for i, head in enumerate(HEADS):
        d.text(LEFT + i * (W + GAP) + W / 2, 26.6, head, size=11, color=P["dim"])
    for name, cells, y, color in (("지금", NOW, 15.4, "blue"), ("XP와\n2003까지", OLD, 2.6, "gray")):
        d.text(4.6, y + 4, name, size=11.5)
        for i, cell in enumerate(cells):
            x = LEFT + i * (W + GAP)
            hot = i in (2, 3)
            d.box(x, y, W, 8, P[color], ec=P["accent"] if hot else None, lw=2.4 if hot else 1.4)
            d.text(x + W / 2, y + 4, cell, size=10.5)
            if i:
                d.arrow(x - GAP - 0.2, y + 4, x + 0.2, y + 4, lw=1.5)


diagram("28-boot-steps", draw, w=11.5, h=3.3, ymax=29)
