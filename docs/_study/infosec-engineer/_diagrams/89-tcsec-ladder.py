"""CH89 1절 TCSEC의 일곱 등급: 한 계단 오를 때마다 새로 답해야 하는 물음 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 40
W, GAP = 13.4, 0.7
STEPS = [
    ("D", "위 등급에\n들지 못함", "chip"),
    ("C1", "내 파일을\n지킬 수 있나", "green"),
    ("C2", "누가 했는지\n남나", "green"),
    ("B1", "주인이 원해도\n시스템이 막나", "blue"),
    ("B2", "규칙에\n빈틈은 없나", "blue"),
    ("B3", "검사하는 곳을\n다 볼 수 있나", "blue"),
    ("A1", "설계가 맞다고\n증명했나", "purple"),
]
GROUPS = [(1, 2, "C: 사용자가 정한다"), (3, 5, "B: 시스템이 막는다"), (6, 6, "A: 증명한다")]
BASE, RISE = 6.6, 3.3


def draw(d):
    P = d.P
    xs = [0.8 + i * (W + GAP) for i in range(len(STEPS))]
    for i, (x, (name, ask, color)) in enumerate(zip(xs, STEPS)):
        h = 11.6 + RISE * i
        d.box(x, BASE, W, h, P[color], r=0.02)
        d.text(x + W / 2, BASE + h - 2.6, name, size=SIZE + 2, weight="bold")
        d.text(x + W / 2, BASE + h - 7.4, ask, size=SIZE - 0.5)
    for a, b, label in GROUPS:
        x1, x2 = xs[a], xs[b] + W
        d.ax.plot([x1 + 0.4, x2 - 0.4], [4.8, 4.8], color=P["accent"], lw=2)
        d.text((x1 + x2) / 2, 2.4, label, size=SIZE - 0.5, color=P["accent"])


diagram("89-tcsec-ladder", draw, w=10, h=YMAX * 0.1, ymax=YMAX)
