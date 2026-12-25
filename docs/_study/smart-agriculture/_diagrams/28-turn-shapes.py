"""28장 2절: 밭 끝에서 도는 모양 셋. 가장 작게 도는 반지름은 4 m, 세 칸의 축척은 같다."""
import math

import numpy as np

from _common import diagram

R, W = 4.0, 2.4                               # 가장 작게 도는 반지름, 작업 폭 [m]
K = 2.12                                      # 1 m가 차지하는 칸
EDGE = 14.5                                   # 머리땅이 시작하는 높이
Q = math.pi / 2


def arc(cx, cy, a0, a1):
    t = np.linspace(a0, a1, round(60 * abs(a1 - a0) / Q))
    return cx + R * np.cos(t), cy + R * np.sin(t)


def draw(d):
    P, ax = d.P, d.ax

    def panel(cx, name, gap, pieces, depth, note):
        """pieces는 (점, 뒤로 가는가, 화살촉을 둘 자리 0~1). 점의 앞값은 머리땅 쪽 깊이, 뒷값은 옆으로 간 거리다."""
        x0 = cx - gap / 2 * K

        def put(depth_m, side_m):
            return x0 + np.asarray(side_m) * K, EDGE + np.asarray(depth_m) * K

        ax.plot([cx - 15.2, cx + 15.2], [EDGE, EDGE], color=P["dim"], lw=1.3, ls=(0, (5, 4)), zorder=1)
        for side, up in ((0, True), (gap, False)):                 # 들어온 줄과 나갈 줄
            x, _ = put(0, side)
            a, b = (EDGE - 6.2, EDGE) if up else (EDGE, EDGE - 6.2)
            ax.plot([x, x], [a, b], color=P["accent"], lw=2.6, zorder=3)
            d.arrow(x, (a + b) / 2 - (1.6 if up else -1.6), x, (a + b) / 2 + (1.6 if up else -1.6), lw=2.0)
        for (u, v), back, at in pieces:
            x, y = put(u, v)
            ax.plot(x, y, color=P["orange" if back else "accent"], lw=2.6, ls=(0, (3, 1.6)) if back else "-", zorder=3)
            m = int(len(x) * at)
            d.arrow(x[m - 3], y[m - 3], x[m + 3], y[m + 3], color=P["orange" if back else "accent"], lw=2.0)
        dx = cx + 13.0
        ax.annotate("", (dx, EDGE), (dx, EDGE + depth * K), zorder=5,
                    arrowprops=dict(arrowstyle="<|-|>", color=P["text"], lw=1.3, shrinkA=0, shrinkB=0, mutation_scale=10))
        d.text(dx + 0.8, EDGE + depth * K / 2, f"{depth:.1f} m", size=11, ha="left")
        a, b = put(0, 0)[0], put(0, gap)[0]
        ax.annotate("", (a, EDGE - 7.4), (b, EDGE - 7.4), zorder=5,
                    arrowprops=dict(arrowstyle="<|-|>", color=P["text"], lw=1.3, shrinkA=0, shrinkB=0, mutation_scale=9))
        d.text((a + b) / 2, EDGE - 9.4, f"{gap:.1f} m", size=11)
        d.text(cx, 42.4, name, size=13, weight="bold")
        d.text(cx, 1.6, note, size=11)

    def line(u0, v0, u1, v1):
        return np.linspace(u0, u1, 60), np.linspace(v0, v1, 60)

    al = math.acos((2 * R + W) / (4 * R))
    h = math.sqrt(4 * R * R - (R + W / 2) ** 2)
    panel(17, "오메가", W, [(arc(0, -R, Q, Q - al), False, 0.5), (arc(h, W / 2, -Q - al, Q + al), False, 0.5),
                          (arc(0, W + R, al - Q, -Q), False, 0.5)], h + R, "도는 길 26.4 m, 32초")
    panel(50, "세 번 꺾기", W, [(arc(0, R, -Q, 0), False, 0.3), (line(R, R, R, W - R), True, 0.5), (arc(0, W - R, 0, Q), False, 0.72)], R,
          "도는 길 18.2 m, 앞뒤로 바꾸기까지 30초")
    d.text(50, EDGE + R * K + 1.9, "뒤로", size=10.5, color=P["orange"])
    far = 4 * W
    panel(83, "U자(네 줄 옆으로)", far, [(arc(0, R, -Q, 0), False, 0.5), (line(R, R, R, far - R), False, 0.5), (arc(0, far - R, 0, Q), False, 0.5)], R,
          "도는 길 14.2 m, 17초")
    d.text(1.0, EDGE + 1.7, "머리땅", size=10.5, color=P["dim"], ha="left")
    d.text(1.0, EDGE - 1.9, "일하는 땅", size=10.5, color=P["dim"], ha="left")


diagram("28-turn-shapes", draw, w=11.6, h=5.2, xmax=100, ymax=45)
