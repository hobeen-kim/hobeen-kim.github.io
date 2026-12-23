"""CH36 2절 CVSS 3.1 벡터의 여덟 칸. CVE-2024-6387의 값이다 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 30
CELLS = [
    ("AV:N", "공격 경로", "네트워크"), ("AC:H", "공격의 어려움", "어려움"),
    ("PR:N", "필요한 권한", "없음"), ("UI:N", "피해자의 행동", "필요 없음"),
    ("S:U", "피해의 범위", "그대로"),
    ("C:H", "기밀성", "크게 잃음"), ("I:H", "무결성", "크게 잃음"), ("A:H", "가용성", "크게 잃음"),
]
GROUPS = [(0, 3, "얼마나 쉽게 뚫리나"), (4, 4, "번지나"), (5, 7, "무엇을 잃나")]
W, GAP, X0 = 11.2, 1.2, 1.0


def left(i):
    return X0 + i * (W + GAP)


def draw(d):
    P = d.P
    for a, b, label in GROUPS:
        x1, x2 = left(a), left(b) + W
        d.ax.plot([x1, x1, x2, x2], [23.2, 24.6, 24.6, 23.2], color=P["accent"], lw=1.6)
        d.text((x1 + x2) / 2, 27.0, label, size=SIZE, color=P["accent"])
    for i, (code, name, value) in enumerate(CELLS):
        x = left(i)
        easy = i in (0, 2, 3)
        d.box(x, 13.0, W, 8.6, P["blue"])
        d.text(x + W / 2, 18.9, code, size=SIZE + 1.5, weight="bold")
        d.text(x + W / 2, 15.3, name, size=SIZE - 1.5, color=P["text"])
        lost = i >= 5
        d.box(x, 2.0, W, 7.4, P["brown"] if easy or lost else P["gray"], ec=P["orange"] if easy or lost else None)
        d.text(x + W / 2, 5.7, value, size=SIZE - 0.5)
        d.arrow(x + W / 2, 12.6, x + W / 2, 9.8, lw=1.4)


diagram("36-cvss-vector", draw, w=11, h=3.4, ymax=YMAX)
