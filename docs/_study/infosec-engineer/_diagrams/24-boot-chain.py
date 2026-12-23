"""CH24 5절 켜지는 차례마다 서명을 확인하는 길과 해시를 재서 TPM에 적는 길 (light/dark PNG)."""
from _common import diagram

STAGES = [("펌웨어\n(UEFI)", "PCR 0"), ("부트로더", "PCR 4"), ("커널", "8번부터의\nPCR"), ("드라이버와\n시작 파일", "8번부터의\nPCR")]
CHECKS = ["보안 부팅", "신뢰 부팅", "신뢰 부팅"]
X0, W, GAP = 19, 13, 9.3


def draw(d):
    P = d.P
    xs = [X0 + i * (W + GAP) for i in range(4)]
    d.text(8.5, 27.7, "어긋나면 막는 길", size=12)
    d.text(8.5, 15.6, "적기만 하는 길\n(측정 부팅)", size=12)

    for x, (name, _) in zip(xs, STAGES):
        d.box(x, 23, W, 9.4, P["blue"])
        d.text(x + W / 2, 27.7, name, size=12)
    for i, label in enumerate(CHECKS):
        x1, x2 = xs[i] + W + 0.4, xs[i + 1] - 0.4
        d.arrow(x1, 27.7, x2, 27.7)
        d.text((x1 + x2) / 2, 30.4, label, size=11, color=P["dim"])
        d.text((x1 + x2) / 2, 25.0, "서명 확인", size=11)

    d.box(xs[0], 1, xs[3] + W - xs[0], 8.6, P["purple"], ec=P["accent"], lw=2.2)
    d.text(8.5, 5.3, "TPM 칩", size=12)
    for x, (_, pcr) in zip(xs, STAGES):
        d.arrow(x + W / 2, 22.6, x + W / 2, 10, color=P["violet"], ls="--")
        d.text(x + W / 2 + 1.4, 16.4, "해시", size=11, ha="left")
        d.text(x + W / 2, 5.3, pcr, size=11.5)


diagram("24-boot-chain", draw, w=11, h=3.9, ymax=34)
