"""20장 5절: 네 가지 방식에서 옛 판(위)과 새 판(아래)이 떠 있는 시간. 높이는 파드 수다 (light/dark PNG)."""
from _common import diagram

U = 1.35            # 파드 하나의 높이
X0, X1 = 22, 97     # 시간이 흐르는 구간
# 이름, 옛 판의 (때, 수) 계단, 새 판의 계단. 때는 0~100이다
ROWS = [
    ("롤링 업데이트", [(0, 3), (34, 2), (44, 1), (54, 0)], [(26, 1), (34, 2), (44, 3)], 41),
    ("Recreate", [(0, 3), (34, 0)], [(46, 3)], 30.2),
    ("카나리", [(0, 3), (26, 2), (72, 1), (77, 0)], [(26, 1), (72, 2), (77, 3)], 19.4),
    ("블루그린", [(0, 3), (82, 0)], [(26, 3)], 8.6),
]


def band(d, steps, base, sign, color):
    ax, P = d.ax, d.P
    at = lambda t: X0 + (X1 - X0) * t / 100
    xs, ys = [at(steps[0][0])], [base]
    for i, (t, n) in enumerate(steps):
        end = steps[i + 1][0] if i + 1 < len(steps) else 100
        xs += [at(t), at(end)]
        ys += [base + sign * n * U] * 2
    xs.append(xs[-1])
    ys.append(base)
    ax.fill(xs, ys, facecolor=P[color], edgecolor=P["edge"], lw=1.3, zorder=2)


def draw(d):
    P = d.P
    at = lambda t: X0 + (X1 - X0) * t / 100
    for name, old, new, base in ROWS:
        d.box(1.5, base - 4.9, 97, 9.8, P["chip"])
        d.text(11, base, name, size=11)
        band(d, old, base, 1, "gray")
        band(d, new, base, -1, "blue")
        d.ax.plot([X0, X1], [base, base], color=P["edge"], lw=1, zorder=3)
        d.text(at(10), base + 2, "옛 판", size=9.5)
        d.text(at(90), base - 2, "새 판", size=9.5)
    d.text(at(40), 30.2 + 2, "빈틈", size=9.5, color=P["orange"])
    d.text(at(49), 19.4 - 2.9, "하나만 두고 지켜본다", size=9, color=P["dim"])
    sw = at(60)
    d.ax.plot([sw, sw], [8.6 - 4.3, 8.6 + 4.3], color=P["accent"], lw=2.4, zorder=6)
    d.text(sw + 0.8, 8.6 + 2, "서비스가 갈아탄다", size=9, ha="left")


diagram("20-strategies", draw, w=10.5, h=4.9, ymax=47)
