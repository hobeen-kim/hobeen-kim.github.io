"""54장 1절: 연결을 새로 맺고 물을 때 오가는 왕복 여덟 번과, 맺어 둔 연결로 물을 때의 한 번 (light/dark PNG).
MySQL 8.4와 Connector/J 26.10 사이에 끼어들어 오간 것을 센 것이다. 네모 하나가 왕복 한 번이다."""
from matplotlib.patches import Rectangle

from _common import badge, diagram

X0, W, H = 17.0, 10.0, 6.0        # 첫 네모의 자리, 네모의 크기. 축 한 단위는 0.1인치다
STEPS = ["길을 튼다", "서버의\n첫인사", "암호 열쇠를\n나눈다", "계정을\n확인한다", "서버 설정을\n묻는다", "글자를\n정한다", "자동 커밋을\n켠다"]


def cell(d, x, y, s, accent=False):
    P = d.P
    d.ax.add_patch(Rectangle((x, y), W, H, facecolor=P["blue"] if accent else P["gray"],
                             edgecolor=P["accent"] if accent else P["edge"], lw=2.4 if accent else 1.1, zorder=4 if accent else 3))
    d.text(x + W / 2, y + H / 2, s, size=10)


def draw(d):
    P = d.P
    y = 12.4
    d.text(X0 - 1.6, y + H / 2, "새로 맺고\n묻기", size=10.5, ha="right")
    for i, s in enumerate(STEPS):
        cell(d, X0 + i * W, y, s)
        badge(d, X0 + (i + 0.5) * W, y + H, i + 1)
    cell(d, X0 + 7 * W + 0.6, y, "쿼리", accent=True)
    top = y + H + 2.8
    d.ax.plot([X0 + 0.3, X0 + 0.3, X0 + 7 * W - 0.3, X0 + 7 * W - 0.3], [top - 0.9, top, top, top - 0.9], color=P["dim"], lw=1.2)
    d.text(X0 + 3.5 * W, top + 1.6, "연결 하나를 맺는 왕복 일곱 번", size=10.5, color=P["dim"])
    y = 2.4
    d.text(X0 - 1.6, y + H / 2, "맺어 둔 연결로\n묻기", size=10.5, ha="right")
    cell(d, X0, y, "쿼리", accent=True)


diagram("54-round-trips", draw, w=10, h=2.5, xmax=100, ymax=25)
