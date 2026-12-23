"""CH33 1절 /etc/passwd 한 줄의 일곱 칸 (light/dark PNG)."""
from _common import diagram

FIELDS = [
    ("sora", "로그인 이름", 10), ("x", "비밀번호\n자리", 9), ("1001", "UID", 10),
    ("1001", "GID\n(기본 그룹)", 11), ("Sora", "설명", 10), ("/home/sora", "홈 디렉터리", 17),
    ("/bin/bash", "로그인 셸", 16),
]


def draw(d):
    P = d.P
    gap = 2.4
    x = (100 - sum(f[2] for f in FIELDS) - gap * (len(FIELDS) - 1)) / 2
    for i, (value, label, w) in enumerate(FIELDS):
        key = label == "UID"
        d.text(x + w / 2, 19.6, str(i + 1), size=11, color=P["dim"])
        d.box(x, 9, w, 8, P["blue"], ec=P["accent"] if key else None, lw=2.4 if key else 1.4)
        d.text(x + w / 2, 13, value, size=13)
        d.text(x + w / 2, 4.2, label, size=11.5)
        if i < len(FIELDS) - 1:
            d.text(x + w + gap / 2, 13, ":", size=15, color=P["dim"])
        x += w + gap


diagram("33-passwd-line", draw, w=11, h=2.5, ymax=22)
