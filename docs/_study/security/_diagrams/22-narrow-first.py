"""찾은 뒤에 남의 것을 빼는 검색과, 볼 수 있는 기록으로 먼저 좁히는 검색 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    h = 7.4
    xs, ws = (1.5, 27.5, 53.5, 79.5), (19, 19, 19, 19)

    def row(y, title, steps):
        d.text(1.5, y + 10.6, title, size=11.5, weight="bold", ha="left")
        for i, (label, fc, ec) in enumerate(steps):
            d.box(xs[i], y, ws[i], h, P[fc], ec=P[ec] if ec else None, lw=2.0 if ec else 1.4)
            d.text(xs[i] + ws[i] / 2, y + h / 2, label, size=10.2)
            if i:
                d.arrow(xs[i - 1] + ws[i - 1] + 0.5, y + h / 2, xs[i] - 0.6, y + h / 2)

    row(17.4, "찾은 뒤에 거른다", (
        ("모두의 기록", "green", None),
        ("가까운 다섯 건\n민지 1, 이웃 4", "blue", None),
        ("이웃의 것을 뺀다", "bg", "accent"),
        ("비서가 읽는 글\n민지의 품삯 1건", "gray", None),
    ))
    row(1.0, "찾기 전에 좁힌다", (
        ("모두의 기록", "green", None),
        ("민지가 볼 수\n있는 기록만", "bg", "accent"),
        ("그 안에서\n가까운 다섯 건", "blue", None),
        ("비서가 읽는 글\n민지의 품삯 3건", "gray", None),
    ))


diagram("22-narrow-first", draw, w=10.4, h=3.1, ymax=30)
