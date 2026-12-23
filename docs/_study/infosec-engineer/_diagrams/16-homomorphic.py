"""CH16 4절 동형암호: 농가의 출하량을 풀지 않고 더한다. 값은 본문의 파일리에 암호(n = 143)와 같다 (light/dark PNG)."""
from math import lcm

from _common import diagram

W, YMAX = 11.6, 33.5
P_, Q_ = 11, 13
N, NN, LAM = P_ * Q_, (P_ * Q_) ** 2, lcm(P_ - 1, Q_ - 1)
FARMS = [(40, 7), (35, 19), (52, 30)]
CIPHERS = [(1 + m * N) * pow(r, N, NN) % NN for m, r in FARMS]
PRODUCT = CIPHERS[0] * CIPHERS[1] * CIPHERS[2] % NN
SUM = (pow(PRODUCT, LAM, NN) - 1) // N * pow(LAM, -1, N) % N
assert CIPHERS == [18449, 13063, 4417] and PRODUCT == 11413 and SUM == 127


def draw(d):
    P = d.P
    ys = [23, 12.5, 2]
    for y, (m, _), c in zip(ys, FARMS, CIPHERS):
        d.box(1, y, 13.5, 6, P["green"])
        d.text(7.75, y + 3, f"농가  {m}상자", size=11)
        d.arrow(14.9, y + 3, 24.6, y + 3)
        d.box(25, y, 11, 6, P["blue"])
        d.text(30.5, y + 3, str(c), size=11.5)
        d.arrow(36.4, y + 3, 45.6, 15.5 + (y - 12.5) * 0.28)
    d.text(19.7, 30.8, "공개키로 암호화", size=10.5, color=P["dim"])
    d.box(46, 8.5, 21, 14, P["gray"], ec=P["accent"], lw=2.2)
    d.text(56.5, 18.9, "분석 회사", size=11.5, weight="bold")
    d.text(56.5, 13.6, "풀지 않고 곱한다\n11413", size=11)
    d.arrow(67.4, 15.5, 77.6, 15.5)
    d.box(78, 8.5, 21, 14, P["purple"])
    d.text(88.5, 18.9, "새싹농장", size=11.5, weight="bold")
    d.text(88.5, 13.6, "개인키로 풀면\n127상자", size=11)
    d.text(56.5, 4.6, "암호문만 본다", size=10.5, color=P["dim"])
    d.text(88.5, 4.6, "40 + 35 + 52", size=10.5, color=P["dim"])


diagram("16-homomorphic", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
