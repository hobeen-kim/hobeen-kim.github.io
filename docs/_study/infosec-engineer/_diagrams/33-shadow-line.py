"""CH33 1절 /etc/shadow 한 줄의 아홉 칸과 해시 칸의 속 (light/dark PNG)."""
from _common import diagram

FIELDS = [
    ("junho", "이름", 8), ("$6$rounds=100000$Xrj8…$buiQ…", "비밀번호 해시", 32),
    ("20809", "마지막으로\n바꾼 날", 9), ("1", "최소\n사용", 6), ("90", "최대\n사용", 6),
    ("7", "경고", 6), ("30", "비활성", 6.6), ("", "계정\n만료일", 7), ("", "예약", 6),
]
PARTS = [("$6$", "해시 알고리즘", 14), ("rounds=100000", "반복 횟수", 20),
         ("Xrj8…", "솔트", 14), ("buiQ…", "해시값", 14)]


def draw(d):
    P = d.P
    gap = 1.5
    x = (100 - sum(f[2] for f in FIELDS) - gap * (len(FIELDS) - 1)) / 2
    for i, (value, label, w) in enumerate(FIELDS):
        key = i == 1
        d.text(x + w / 2, 41, str(i + 1), size=11, color=P["dim"])
        d.box(x, 31, w, 7.6, P["blue"] if value else P["chip"],
              ec=P["accent"] if key else None, lw=2.4 if key else 1.4)
        d.text(x + w / 2, 34.8, value or "(빔)", size=12 if value else 10,
               color=P["text"] if value else P["dim"])
        d.text(x + w / 2, 26.4, label, size=11)
        if i < len(FIELDS) - 1:
            d.text(x + w + gap / 2, 34.8, ":", size=14, color=P["dim"])
        if key:
            hash_mid = x + w / 2
        x += w + gap

    total = sum(p[2] for p in PARTS) + 1.6 * (len(PARTS) - 1)
    px = max(hash_mid - total / 2, 1)
    d.arrow(hash_mid, 23.6, hash_mid, 17.6, lw=1.6)
    for value, label, w in PARTS:
        d.box(px, 8.6, w, 7.6, P["blue"])
        d.text(px + w / 2, 12.4, value, size=12)
        d.text(px + w / 2, 4.6, label, size=11)
        px += w + 1.6


diagram("33-shadow-line", draw, w=12, h=4.4, ymax=43)
