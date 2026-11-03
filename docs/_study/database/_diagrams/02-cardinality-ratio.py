"""2장 6절: 관계의 대응 수. 1:1(사람과 여권), 1:N(부서와 직원), N:M(학생과 강좌)을 점과 선으로 보인다."""
from _common import diagram

PW, GAP = 31.3, 2.0


def panel(d, x0, title, lh, rh_, left, right, links):
    P = d.P
    d.box(x0, 1, PW, 38, P["gray"], lw=1.0)
    d.ax.patches[-1].set_zorder(0.1)
    d.text(x0 + PW / 2, 35.4, title, size=10.5, weight="bold")
    lx, rx, cw, ch = x0 + 2.0, x0 + 19.8, 9.5, 5.0
    d.text(lx + cw / 2, 30.2, lh, size=8.8, color=P["dim"])
    d.text(rx + cw / 2, 30.2, rh_, size=8.8, color=P["dim"])

    def ys(n):
        return [24, 16, 8] if n == 3 else [21, 12]

    ly, ry = ys(len(left)), ys(len(right))
    for a, b in links:
        d.ax.plot([lx + cw, rx], [ly[a], ry[b]], color=P["accent"], lw=1.6, zorder=0.9)
    for y, s in zip(ly, left):
        d.box(lx, y - ch / 2, cw, ch, P["blue"], lw=1.1)
        d.text(lx + cw / 2, y, s, size=8.6)
    for y, s in zip(ry, right):
        d.box(rx, y - ch / 2, cw, ch, P["green"], lw=1.1)
        d.text(rx + cw / 2, y, s, size=8.6)


def draw(d):
    x = [1, 1 + PW + GAP, 1 + 2 * (PW + GAP)]
    panel(d, x[0], "1:1  사람과 여권", "사람", "여권", ["민준", "서연", "지우"],
          ["여권 A", "여권 B", "여권 C"], [(0, 0), (1, 1), (2, 2)])
    panel(d, x[1], "1:N  부서와 직원", "부서", "직원", ["개발팀", "영업팀"],
          ["한도윤", "윤서아", "오지훈"], [(0, 0), (0, 1), (1, 2)])
    panel(d, x[2], "N:M  학생과 강좌", "학생", "강좌", ["2024001", "2024002", "2024003"],
          ["데이터베이스", "운영체제", "통계학"], [(0, 0), (0, 1), (0, 2), (1, 0), (2, 0), (2, 2)])


diagram("02-cardinality-ratio", draw, w=13, h=5.2, xmax=100, ymax=40)
