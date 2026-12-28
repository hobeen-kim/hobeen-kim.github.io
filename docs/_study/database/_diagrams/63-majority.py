"""63장 3절: 위는 다섯 대가 셋과 둘로 갈라진 모습, 아래는 셋에 적고 다른 셋에게 묻는 모습 (light/dark PNG)."""
from _common import diagram

W, H = 11.0, 6.0                                  # 서버 한 대
XS = [3.4, 16.2, 29.0, 51.4, 64.2]                # 다섯 대의 왼쪽 끝. 위와 아래가 같은 자리다
NAMES = ["서울 1", "서울 2", "서울 3", "전주 1", "전주 2"]


def servers(d, y, fill, on=(), dim=()):
    P = d.P
    for i, x in enumerate(XS):
        d.box(x, y, W, H, P["bg"] if i in dim else P[fill], ec=P["accent"] if i in on else None,
              lw=2.6 if i in on else 1.3)
        d.text(x + W / 2, y + H / 2 - 0.1, NAMES[i], size=10.5, color=P["dim"] if i in dim else None)


def draw(d):
    P = d.P
    # 위: 선이 끊겨 셋과 둘로 갈라졌다
    d.box(1.4, 34.0, 40.6, 9.2, P["chip"], ec=P["accent"], lw=1.8)
    d.box(49.4, 34.0, 27.8, 9.2, P["chip"])
    servers(d, 35.6, "purple", dim=(3, 4))
    for a, b in ((42.6, 44.2), (47.2, 48.8)):
        d.ax.plot([a, b], [38.6, 38.6], color=P["orange"], lw=2.4, ls=(0, (2, 1.4)))
    d.text(45.7, 38.5, "x", size=14, color=P["orange"], weight="bold")
    d.text(21.7, 46.0, "셋이 통한다", size=10.5)
    d.text(63.3, 46.0, "둘이 통한다", size=10.5)
    d.text(21.7, 30.9, "계속한다", size=11, color=P["accent"])
    d.text(63.3, 30.9, "멈춘다", size=11, color=P["dim"])

    d.ax.plot([1, 78], [27.0, 27.0], color=P["edge"], lw=1.0, ls=":", zorder=1)

    # 아래: 어떤 셋과 다른 셋도 한 대는 겹친다
    servers(d, 9.6, "blue", on=(2,), dim=(3, 4))

    def bracket(a, b, tip, y, label, ly):
        x1, x2 = XS[a] + 0.3, XS[b] + W - 0.3
        d.ax.plot([x1, x1, x2, x2], [tip, y, y, tip], color=P["accent"], lw=1.8, solid_joinstyle="miter")
        d.text((x1 + x2) / 2, ly, label, size=10.5)

    bracket(0, 2, 17.0, 19.0, "셋에 적는다", 21.6)
    bracket(2, 4, 8.2, 6.2, "다른 셋에게 묻는다", 3.4)


diagram("63-majority", draw, w=7.9, h=4.8, xmax=79, ymax=48)
