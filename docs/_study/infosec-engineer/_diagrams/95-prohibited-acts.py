"""CH95 3절 정보통신망법이 금지한 행위와 노리는 곳 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 47
H, STEP = 5.8, 7.6
ACTS = [
    ("제49조의2", "속여서 받아 내기"),
    ("제48조 1항", "권한 없는 침입"),
    ("제48조 4항", "뒷문 설치와 유포"),
    ("제48조 2항", "악성프로그램 유포"),
    ("제48조 3항", "장애 유발"),
    ("제49조", "정보 훼손, 비밀 침해"),
]
# (첫 줄, 마지막 줄, 이름, 색)
TARGETS = [
    (0, 0, "사람(민지)", "gray"),
    (1, 2, "들어가는 문\n(로그인 화면)", "purple"),
    (3, 4, "일하는 서버\n(web, db)", "blue"),
    (5, 5, "저장된 정보(회원, 주문)", "green"),
]


def top(i):
    return YMAX - 1.2 - i * STEP


def draw(d):
    P = d.P
    for i, (law, act) in enumerate(ACTS):
        y = top(i) - H
        d.text(1, y + H / 2, law, size=SIZE, ha="left", color=P["dim"])
        d.box(13, y, 35, H, P["brown"], ec=P["orange"])
        d.text(30.5, y + H / 2, act, size=SIZE)
        d.arrow(48.6, y + H / 2, 65.4, y + H / 2, color=P["orange"])
    for a, b, name, color in TARGETS:
        y0, y1 = top(b) - H, top(a)
        d.box(66, y0, 33, y1 - y0, P[color])
        d.text(82.5, (y0 + y1) / 2, name, size=SIZE, weight="bold")


diagram("95-prohibited-acts", draw, w=9.6, h=YMAX * 0.1, ymax=YMAX)
