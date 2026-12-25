"""15장 2절: 선에서 50 cm 벗어난 트랙터가 세 가지 방법으로 선에 돌아오는 자취(흉내 낸 결과).

뒤축 한가운데를 점 하나로 보는 자전거 모형이다. 앞바퀴는 명령을 0.4초 늦게 따라간다고 놓았다.
"""
import math

from _common import diagram

L, V, DT = 2.1, 3.5 / 3.6, 0.05               # 앞뒤 축 사이 [m], 속력 [m/s], 셈하는 간격 [s]
LIMIT, LAG = math.radians(35), 0.4            # 바퀴를 꺾는 한계, 명령을 따라가는 데 걸리는 시간 [s]


def offset_only(y, th):
    return -0.3 * y


def pursue(look):
    def rule(y, th):
        alpha = math.asin(max(-1, min(1, -y / look))) - th
        return math.atan(2 * L * math.sin(alpha) / look)
    return rule


def track(rule, meters):
    x, y, th, d = 0.0, 0.5, 0.0, 0.0
    xs, ys = [x], [y * 100]
    while x < meters:
        want = max(-LIMIT, min(LIMIT, rule(y, th)))
        d += (want - d) * DT / LAG
        th += V / L * math.tan(d) * DT
        x += V * math.cos(th) * DT
        y += V * math.sin(th) * DT
        xs.append(x)
        ys.append(y * 100)
    return xs, ys


def draw(d):
    P = d.P
    ax = d.chart("앞으로 나아간 거리(m)", "선에서 벗어난 거리(cm)", rect=(0.085, 0.14, 0.885, 0.80), xlim=(0, 20), ylim=(-75, 82),
                 xticks=range(0, 21, 5), yticks=[-60, -30, 0, 30, 60])
    ax.axhline(0, color=P["dim"], lw=1.2, ls=(0, (4, 3)), zorder=1)
    for rule, color in ((offset_only, "orange"), (pursue(1.0), "violet"), (pursue(3.0), "accent")):
        ax.plot(*track(rule, 20.2), color=P[color], lw=2.5, zorder=3)
    ax.text(11.3, -42, "벗어난 만큼만 꺾기", color=P["orange"], fontsize=11.5, ha="left", va="center")
    ax.annotate("1 m 앞을 겨누기", (2.72, -9), (1.75, -40), color=P["violet"], fontsize=11.5, ha="center", va="center",
                arrowprops=dict(arrowstyle="-|>", color=P["violet"], lw=1.4))
    ax.annotate("3 m 앞을 겨누기", (3.05, 26), (5.4, 50), color=P["accent"], fontsize=11.5, ha="center", va="center",
                arrowprops=dict(arrowstyle="-|>", color=P["accent"], lw=1.4))
    ax.text(19.9, 5.5, "따라갈 선", color=P["dim"], fontsize=10.5, ha="right", va="center")
    ax.text(19.9, 77, "예시 자료", color=P["dim"], fontsize=10, ha="right", va="center")


if __name__ == "__main__":
    diagram("15-weave", draw, w=11, h=4.7)
