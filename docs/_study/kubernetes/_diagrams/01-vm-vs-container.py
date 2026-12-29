"""01장 3절: 가상 머신은 커널까지 따로, 컨테이너는 커널 하나를 함께 쓴다 (light/dark PNG)."""
from _common import diagram

APPS = [("장부", "파이썬 3.6"), ("farm-api", "파이썬 3.14")]
HALF, W = 44, 21


def stack(d, x, y, name, py, fc):
    """앱 하나와 그 앱이 기대는 파일."""
    for i, (label, color) in enumerate((("배포판의 파일", d.P["bg"]), (py, d.P["bg"]), (name, fc))):
        d.box(x + 1.5, y + i * 6.2, W - 3, 5.2, color)
        d.text(x + W / 2, y + i * 6.2 + 2.6, label, size=10)


def draw(d):
    P = d.P
    for x0, title in ((1, "가상 머신"), (55, "컨테이너")):
        d.text(x0 + HALF / 2, 53.4, title, size=12)
        d.box(x0, 1.5, HALF, 6, P["gray"])
        d.text(x0 + HALF / 2, 4.5, "하드웨어", size=10)

    d.box(1, 9.2, HALF, 6, P["gray"])
    d.text(1 + HALF / 2, 12.2, "하이퍼바이저", size=10)
    for i, (name, py) in enumerate(APPS):
        x = 1 + i * (HALF - W)
        d.box(x, 17.2, W, 33, P["chip"])
        d.text(x + W / 2, 47.8, "가상 머신", size=9.5, color=P["dim"])
        d.box(x + 1.5, 18.9, W - 3, 5.6, P["gray"], ec=P["accent"], lw=2.6)
        d.text(x + W / 2, 21.7, "커널", size=10)
        stack(d, x, 26.2, name, py, P["blue"])

    d.box(55, 9.2, HALF, 6, P["gray"], ec=P["accent"], lw=2.6)
    d.text(55 + HALF / 2, 12.2, "커널 하나", size=10)
    for i, (name, py) in enumerate(APPS):
        x = 55 + i * (HALF - W)
        d.box(x, 17.2, W, 23.8, P["blue"])
        d.text(x + W / 2, 38.6, "컨테이너", size=9.5, color=P["dim"])
        stack(d, x, 18.7, name, py, P["bg"])


diagram("01-vm-vs-container", draw, w=11, h=6.1, ymax=55.5)
