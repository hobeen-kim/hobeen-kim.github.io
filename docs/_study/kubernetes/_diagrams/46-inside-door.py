"""46장 1절: 셋째 문 안에서는 고치는 일이 모두 끝난 다음에 확인한다 (light/dark PNG)."""
from _common import diagram

PHASES = [
    ("고치기", ["내장 플러그인", "고치는 정책", "고치는 웹훅"]),
    ("확인하기", ["내장 플러그인", "확인하는 정책", "확인하는 웹훅"]),
]


def draw(d):
    P = d.P
    d.box(15, 9, 71, 31.5, P["chip"])
    d.text(17, 38, "어드미션", size=11, ha="left")
    d.box(1, 19, 10.5, 9, P["gray"])
    d.text(6.25, 23.5, "인가를\n지난 요청", size=10)
    d.box(90, 19, 9, 9, P["purple"])
    d.text(94.5, 23.5, "etcd", size=11)

    for x, (name, items) in zip((17.5, 61), PHASES):
        d.box(x, 11, 22.5, 24, P["purple"])
        d.text(x + 11.25, 32.4, name, size=11)
        for i, item in enumerate(items):
            y = 26 - i * 5.6
            d.box(x + 2, y - 1.6, 18.5, 4.2, P["bg"])
            d.text(x + 11.25, y + 0.5, item, size=9.8)
    d.box(44, 19, 13, 9, P["gray"])
    d.text(50.5, 23.5, "스키마 검사", size=10)

    for a, b in ((11.9, 17.1), (40.4, 43.6), (57.4, 60.6), (83.9, 89.6)):
        d.arrow(a, 23.5, b, 23.5)
    d.arrow(72.25, 10.6, 72.25, 4.6, color=P["orange"])
    d.text(72.25, 2.4, "거절", size=10.5, color=P["orange"])


diagram("46-inside-door", draw, w=11.5, h=4.8, ymax=42)
