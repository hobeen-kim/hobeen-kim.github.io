"""CH31 6절 전원에서 타깃까지 부팅의 차례 (light/dark PNG)."""
from _common import diagram

STEPS = [("펌웨어\n(BIOS, UEFI)", 14, "gray"), ("부트로더\n(GRUB)", 11.5, "blue"), ("커널", 9, "blue"),
         ("1번 프로세스\nsystemd\n(옛 init)", 14, "blue")]
TARGETS = [("rescue.target\n런레벨 1, 복구", 27.2), ("multi-user.target\n런레벨 3, 텍스트", 15.6),
           ("graphical.target\n런레벨 5, 그래픽", 4)]


def draw(d):
    P = d.P
    mid = 20
    d.text(3, mid, "전원", size=12, color=P["dim"])
    x = 9.2
    d.arrow(5.6, mid, 8.9, mid)
    for i, (label, w, color) in enumerate(STEPS):
        last = i == len(STEPS) - 1
        d.box(x, mid - 6, w, 12, P[color], ec=P["accent"] if last else None, lw=2.2 if last else 1.4)
        d.text(x + w / 2, mid, label, size=11.5)
        if not last:
            d.arrow(x + w + 0.3, mid, x + w + 3.5, mid)
            x += w + 3.8
        else:
            x += w
    for label, y in TARGETS:
        d.arrow(x + 0.4, mid, 78.1, y + 4.4, lw=1.6)
        d.box(78.5, y, 20.5, 8.8, P["blue"] if "multi" in label else P["chip"])
        d.text(88.75, y + 4.4, label, size=11.5)


diagram("31-boot", draw, w=11.5, h=4.4, ymax=40)
