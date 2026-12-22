"""CH04 2절 스코프와 사용자의 권한이 겹치는 만큼만 할 수 있다 (light/dark PNG)."""
import math

from matplotlib.patches import Circle, Polygon

from _common import diagram


def draw(d):
    P = d.P
    cy, r, left, right = 20.0, 18.4, 40.0, 60.0
    for x, color in ((left, "blue"), (right, "green")):
        d.ax.add_patch(Circle((x, cy), r, facecolor=P[color], edgecolor=P["edge"], lw=1.4, zorder=1))

    # 두 원이 겹치는 자리
    half = math.acos((right - left) / 2 / r)
    arc = [half * (i / 40 * 2 - 1) for i in range(41)]
    lens = [(left + r * math.cos(a), cy + r * math.sin(a)) for a in arc]
    lens += [(right - r * math.cos(a), cy - r * math.sin(a)) for a in arc]
    d.ax.add_patch(Polygon(lens, closed=True, facecolor=P["bg"], edgecolor=P["accent"], lw=2.0, zorder=2))

    d.text(left - 8, 41.2, "앱이 받은 허락 (스코프)", size=11)
    d.text(right + 8, 41.2, "사용자가 할 수 있는 일", size=11)
    d.text(50, cy + 9.0, "실제로\n할 수 있는 일", size=10.5, color=P["accent"])

    def case(x, who, result, color):
        d.text(x, cy + 0.4, who, size=10)
        d.text(x, cy - 6.6, result, size=10.5, color=P[color])

    case(31, "준호가\n새싹농장 웹으로\n밭 이름을 바꾼다", "거절", "orange")
    case(50, "민지가\n새싹농장 웹으로\n밭 이름을 바꾼다", "통과", "accent")
    case(69, "민지가\n수확일지로\n밭 이름을 바꾼다", "거절", "orange")


diagram("04-overlap", draw, w=10.5, h=4.6, ymax=43.8)
