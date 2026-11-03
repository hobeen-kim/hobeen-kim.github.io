"""21장 그림: 낙관적 락(version 컬럼) 흐름. 원본 mermaid 시퀀스의 뒷부분을 옮겼다."""
from _common import diagram


def lane(d, x, name, fc):
    P = d.P
    d.box(x - 9, 43, 18, 5, fc)
    d.text(x, 45.5, name, size=11)
    d.ax.plot([x, x], [1.5, 42.8], color=P["edge"], lw=1.1, ls=(0, (4, 3)), zorder=1)


def label(d, x, y, s, color, size=10, ha="center"):
    d.ax.text(x, y, s, fontsize=size, color=color, ha=ha, va="center", zorder=6,
              bbox=dict(facecolor=d.P["bg"], edgecolor="none", pad=1.2))


def draw(d):
    P = d.P
    x1, xdb, x2 = 12, 50, 84
    lane(d, x1, "클라이언트 1", P["blue"])
    lane(d, xdb, "데이터베이스", P["green"])
    lane(d, x2, "클라이언트 2", P["blue"])

    msgs = [
        (38.5, x1, xdb, "SELECT id=1 → version=1", "text"),
        (32, x2, xdb, "SELECT id=1 → version=1", "text"),
        (25, x1, xdb, "UPDATE ... WHERE version=1 → version=2 (성공)", "accent"),
        (18.5, x2, xdb, "UPDATE ... WHERE version=1 → 0행 변경 (충돌)", "orange"),
        (4.5, x2, xdb, "UPDATE ... WHERE version=2 → version=3 (성공)", "accent"),
    ]
    for y, a, b, text, ckey in msgs:
        color = P["dim"] if ckey == "text" else P[ckey]
        off = 0.6 if b > a else -0.6
        d.arrow(a, y, b - off, y, color=color)
        label(d, (a + b) / 2, y + 2.0, text, P["text"] if ckey == "text" else P[ckey])

    # 클라이언트 2의 재시도(자기 자신에게 돌아오는 화살표)
    d.arrow(x2 + 0.4, 13.2, x2 + 0.4, 9.6, color=P["violet"], rad=-1.4)
    label(d, x2 - 1.5, 11.4, "재시도: 다시 SELECT → version=2", P["violet"], ha="right")


diagram("21-optimistic-flow", draw, w=12, h=5.6, xmax=100, ymax=49)
