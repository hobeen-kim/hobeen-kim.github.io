"""CH51 3절 인증서 고정이 있을 때 진짜 서버와 가운데 낀 서버가 가려지는 모습 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
LANES = [
    ("진짜 서버", "우리 키로 된 인증서", "blue", ["맞다", "있다", "연결"], True),
    ("가운데 낀 서버", "심어 둔 루트가\n내준 인증서", "brown", ["맞다", "없다", "끊음"], False),
]


def draw(d):
    P = d.P
    heads = [(40, "인증 경로가 믿는 루트로\n이어지는가"), (64, "앱에 적어 둔 키가\n경로에 있는가"), (87, "결과")]
    for x, label in heads:
        d.text(x, 32.4, label, size=SIZE, color=P["dim"])
    for i, (name, sub, color, marks, ok) in enumerate(LANES):
        y = 17.4 - i * 14.6
        d.box(1, y, 25, 11, P[color])
        lines = sub.count("\n") + 1
        d.text(13.5, y + (8.4 if lines == 2 else 7.4), name, size=SIZE)
        d.text(13.5, y + (3.9 if lines == 2 else 3.9), sub, size=SIZE - 1.5)
        prev = 26.6
        for (x, _), mark in zip(heads, marks):
            last = x == heads[-1][0]
            good = mark in ("맞다", "있다", "연결")
            line = P["accent"] if ok else P["orange"]
            w = 15
            d.arrow(prev, y + 5.5, x - w / 2 - 0.8, y + 5.5, color=line)
            d.box(x - w / 2, y + 2.2, w, 6.6, P["chip"], ec=line if last or not good else None,
                  lw=2.4 if last or not good else 1.4)
            d.text(x, y + 5.5, mark, size=SIZE)
            prev = x + w / 2 + 0.6


diagram("51-pinning", draw, w=11, h=3.9, ymax=36)
