"""CH4 5절 HTTPS가 지키는 구간과 따로 켜야 하는 구간 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    w, h, y = 15, 7.6, 2.6
    nodes = [(1.5, "민지의\n브라우저", "gray"), (28.9, "로드 밸런서", "chip"),
             (56.3, "새싹농장 API", "blue"), (83.5, "데이터베이스", "green")]
    for x, label, color in nodes:
        d.box(x, y, w, h, P[color])
        d.text(x + w / 2, y + h / 2, label, size=10.6)
    mid = y + h / 2
    for i, (a, b) in enumerate(zip(nodes, nodes[1:])):
        x1, x2 = a[0] + w + 0.4, b[0] - 0.4
        kept = i == 0
        d.arrow(x1, mid, x2, mid, color=None if kept else P["orange"], lw=3.0 if kept else 1.8,
                ls="-" if kept else "--", style="<|-|>")
        d.text((x1 + x2) / 2, mid + 2.5, "HTTPS" if kept else "따로 켠다", size=10,
               color=None if kept else P["orange"])


diagram("04-https-path", draw, w=10.4, h=1.3, ymax=13)
