"""27장 1절: 답이 같은 두 식을 나무로 그리고, 연산 사이를 지나는 행의 수를 견준 모습 (light/dark PNG)."""
import matplotlib.pyplot as plt

from _common import diagram

W, H = 21, 5.0  # 마디의 크기. 축 한 단위는 0.1인치다


def draw(d):
    P = d.P
    plt.rcParams["font.family"] = [plt.rcParams["font.family"][0], "DejaVu Sans"]  # ⋈는 한글 글꼴에 없다

    def node(cx, cy, s, color, w=W, size=10.5):
        d.box(cx - w / 2, cy - H / 2, w, H, P[color])
        d.text(cx, cy - 0.1, s, size=size)

    def edge(x1, y1, x2, y2, rows, side=1, hot=False):
        """아래 마디에서 위 마디로. 지나가는 행의 수를 옆에 적는다."""
        color = P["accent"] if hot else P["edge"]
        d.arrow(x1, y1 + H / 2 + 0.2, x2, y2 - H / 2 - 0.1, color=color, lw=2.2 if hot else 1.6)
        d.text((x1 + x2) / 2 + side * 1.6, (y1 + y2) / 2, f"{rows}행", size=10,
               color=P["accent"] if hot else P["dim"], ha="left" if side > 0 else "right")

    y0, y1, y2, y3 = 4.2, 15.8, 27.4, 39.0
    sigma, pi = "σ[region = '전북']", "π[name, ordered_at]"

    # 소라: 잇고 나서 고른다
    d.text(24, 46.4, "소라의 식", size=11)
    node(11.5, y0, "orders", "blue", w=15)
    node(36.5, y0, "member", "blue", w=15)
    node(24, y1, "⋈", "purple", size=13)
    node(24, y2, sigma, "purple")
    node(24, y3, pi, "purple")
    edge(11.5, y0, 19, y1, 13, side=-1)
    edge(36.5, y0, 29, y1, 6)
    edge(24, y1, 24, y2, 13, hot=True)
    edge(24, y2, 24, y3, 4)

    # 개발자: 고르고 나서 잇는다
    d.text(76, 46.4, "개발자의 식", size=11)
    node(63.5, y0, "orders", "blue", w=15)
    node(88.5, y0, "member", "blue", w=15)
    node(88.5, y1, sigma, "purple")
    node(76, y2, "⋈", "purple", size=13)
    node(76, y3, pi, "purple")
    edge(63.5, y0, 71, y2, 13, side=-1)
    edge(88.5, y0, 88.5, y1, 6)
    edge(88.5, y1, 81, y2, 2, hot=True)
    edge(76, y2, 76, y3, 4)
    d.ax.plot([50, 50], [2, 47], color=P["edge"], lw=1.0, ls=":", zorder=1)


diagram("27-two-trees", draw, w=10, h=4.85, xmax=100, ymax=48.5)
