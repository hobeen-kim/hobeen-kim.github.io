"""22장 3절: 재귀 CTE가 유진에서 시작해 한 바퀴에 한 층씩 내려가는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

W, H = 10, 4.2
# 이름: (가운데 x, 층)
PEOPLE = {"유진": (50, 0),
          "소라": (27, 1), "준호": (50, 1), "서연": (73, 1),
          "하은": (27, 2), "도윤": (43.5, 2), "민서": (56.5, 2), "지우": (73, 2)}
LINES = [("유진", "소라"), ("유진", "준호"), ("유진", "서연"),
         ("소라", "하은"), ("준호", "도윤"), ("준호", "민서"), ("서연", "지우")]
BANDS = [("위 토막", "첫 행", "depth 1"), ("아래 토막", "1바퀴", "depth 2"),
         ("아래 토막", "2바퀴", "depth 3"), ("아래 토막", "3바퀴", "")]


def draw(d):
    P, ax = d.P, d.ax
    top, step = 36.0, 9.2
    ys = [top - 3.6 - step * k for k in range(4)]
    for k, (part, turn, depth) in enumerate(BANDS):
        y = ys[k]
        d.text(2, y + 1.3, turn, size=10.5, ha="left")
        d.text(2, y - 1.5, part, size=9, color=P["dim"], ha="left")
        d.text(98, y, depth, size=10, color=P["dim"], ha="right")
        if k < 3:
            ax.plot([1, 99], [y - step / 2] * 2, color=P["edge"], lw=0.9, ls=(0, (4, 4)), zorder=1)
    for a, b in LINES:
        (xa, ka), (xb, kb) = PEOPLE[a], PEOPLE[b]
        d.arrow(xa, ys[ka] - H / 2 - 0.1, xb, ys[kb] + H / 2 + 0.1, lw=1.5)
    for name, (x, k) in PEOPLE.items():
        d.box(x - W / 2, ys[k] - H / 2, W, H, P["blue"], r=0.02)
        d.text(x, ys[k] - 0.1, name, size=10.5)
    x0, w = 34, 32
    ax.add_patch(Rectangle((x0, ys[3] - H / 2), w, H, facecolor=P["bg"], edgecolor=P["edge"],
                           lw=1.2, ls=(0, (3, 3)), zorder=2))
    d.text(x0 + w / 2, ys[3] - 0.1, "새로 들어온 행이 없다: 끝", size=10, color=P["dim"])


diagram("22-org-rounds", draw, w=10, h=3.7, xmax=100, ymax=37)
