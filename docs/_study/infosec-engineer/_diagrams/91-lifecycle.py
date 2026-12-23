"""CH91 1절 민지의 정보가 새싹농장을 지나는 길과 단계마다의 조문 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 38
STEPS = [
    ("모으기", "제15조, 제22조", "2절, 3절"),
    ("쓰기", "제15조, 제18조", "2절"),
    ("넘기기", "제17조, 제26조", "4절"),
    ("파기", "제21조", "5절"),
]


def draw(d):
    P = d.P
    d.box(1, 15.6, 13, 10.6, P["gray"])
    d.text(7.5, 22.6, "민지", size=SIZE + 1, weight="bold")
    d.text(7.5, 18.9, "정보주체", size=SIZE)

    d.box(21, 1.2, 78, 35.6, P["chip"])
    d.text(23.4, 33.2, "새싹농장", size=SIZE + 1, weight="bold", ha="left")
    d.text(34.0, 33.1, "개인정보처리자", size=SIZE, color=P["accent"], ha="left")

    w, gap = 15.3, 4.0
    for i, (name, law, where) in enumerate(STEPS):
        x = 23.4 + i * (w + gap)
        d.box(x, 14.6, w, 12.6, P["blue"])
        d.text(x + w / 2, 24.2, name, size=SIZE + 1, weight="bold")
        d.text(x + w / 2, 20.6, law, size=SIZE - 0.5)
        d.text(x + w / 2, 17.2, where, size=SIZE - 0.5, color=P["dim"])
        if i:
            d.arrow(x - gap + 0.3, 20.9, x - 0.3, 20.9)
    d.arrow(14.4, 20.9, 23.0, 20.9)

    d.box(23.4, 4.0, 73.2, 6.6, P["gray"])
    d.text(60.0, 7.3, "소라 (개인정보취급자)", size=SIZE)


diagram("91-lifecycle", draw, w=9.6, h=YMAX * 0.108, ymax=YMAX)
