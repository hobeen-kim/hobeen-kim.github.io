"""폴더에 묶인 믿음과 내용에 묶인 믿음: 설정이 바뀐 다음 날 아침이 갈린다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    left, change, opened, right = 20, 57, 77, 98.5
    h = 5.4
    rows = (
        (13.2, "폴더를\n믿는다", (
            (left, change, "green", "믿는다", False),
            (change, opened, "green", "여전히 믿는다", False),
            (opened, right, "brown", "묻지 않고\n바뀐 명령이 돈다", True))),
        (3.6, "내용을\n믿는다", (
            (left, change, "green", "믿는다", False),
            (change, opened, "gray", "믿음이 풀린다", False),
            (opened, right, "gray", "멈추고\n다시 묻는다", None))),
    )
    for y, name, spans in rows:
        d.text(9.5, y + h / 2, name, size=11)
        for x1, x2, color, label, hot in spans:
            edge = P["orange"] if hot else (P["accent"] if hot is None else None)
            d.box(x1 + 0.25, y, x2 - x1 - 0.5, h, P[color], ec=edge, lw=2 if edge else 1.1, r=0.02)
            d.text((x1 + x2) / 2, y + h / 2, label, size=10.4)
    for x, t in ((left, "처음 열고\n믿는다고 누른 날"), (change, "설정을 바꾼 커밋이\n들어온 날"), (opened, "다음 날 아침\n도구를 켤 때")):
        d.ax.plot([x, x], [2.0, 20.2], color=P["edge"], lw=1.1, ls=(0, (4, 3)), zorder=0.5)
        d.text(x, 22.8, t, size=10.2)


diagram("24-trust-once", draw, w=10.4, h=2.8, ymax=26)
