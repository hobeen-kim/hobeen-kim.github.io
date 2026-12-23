"""CH39 1절 1형과 2형 하이퍼바이저, 컨테이너의 층 (light/dark PNG)."""
from _common import diagram

W, X = 31.0, [1.0, 34.5, 68.0]
ROW, GAP = 6.4, 1.1


def draw(d):
    P = d.P

    def layer(x, i, label, color, ec=None):
        d.box(x, 1.4 + i * (ROW + GAP), W, ROW, P[color], ec=P[ec] if ec else None, lw=2.4 if ec else 1.4)
        d.text(x + W / 2, 1.4 + i * (ROW + GAP) + ROW / 2, label, size=11.5)

    def cells(x, i, h, items, color):
        n, g = len(items), 1.0
        w = (W - g * (n - 1)) / n
        y = 1.4 + i * (ROW + GAP)
        for k, label in enumerate(items):
            d.box(x + k * (w + g), y, w, h, P[color])
            d.text(x + k * (w + g) + w / 2, y + h / 2, label, size=10.5)

    for x, title in zip(X, ["1형 하이퍼바이저", "2형 하이퍼바이저", "컨테이너"]):
        d.text(x + W / 2, 43.0, title, size=12.5, weight="bold")
        layer(x, 0, "하드웨어", "gray")
    guest = "앱\n\n게스트\n운영체제"
    layer(X[0], 1, "하이퍼바이저", "purple", "accent")
    cells(X[0], 2, 15.5, [guest, guest], "blue")
    layer(X[1], 1, "호스트 운영체제", "gray")
    layer(X[1], 2, "하이퍼바이저", "purple", "accent")
    cells(X[1], 3, 15.5, [guest, guest], "blue")
    layer(X[2], 1, "호스트 운영체제의 커널", "purple", "accent")
    cells(X[2], 2, 9.5, ["앱\n라이브러리"] * 3, "blue")


diagram("39-stacks", draw, w=11, h=4.55, ymax=46)
