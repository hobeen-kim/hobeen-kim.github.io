"""남의 코드가 우리에게 오는 길과, 그 길에서 뚫린 세 자리 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    w, h, y, gap = 15.6, 6.4, 20.4, 4.3
    names = (("만드는 사람", "gray"), ("소스 저장소", "chip"), ("빌드", "chip"), ("패키지 저장소", "chip"), ("새싹농장", "blue"))
    xs = [2.4 + i * (w + gap) for i in range(5)]
    for i, (x, (name, color)) in enumerate(zip(xs, names)):
        d.box(x, y, w, h, P[color])
        d.text(x + w / 2, y + h / 2, name, size=10.8)
        if i < 4:
            d.arrow(x + w + 0.3, y + h / 2, x + w + gap - 0.3, y + h / 2)
    doors = (
        (0, "맡긴 관리자가\n공격자였다", "xz"),
        (2, "만드는 도중에\n코드가 섞였다", "SolarWinds, TanStack"),
        (3, "올리는 계정을\n빼앗겼다", "axios"),
    )
    for i, what, who in doors:
        x = xs[i] - 0.9
        bw = w + 1.8
        d.box(x, 6.2, bw, 7.4, P["brown"], ec=P["orange"], lw=2)
        d.text(x + bw / 2, 9.9, what, size=10.4)
        d.arrow(x + bw / 2, 14.0, x + bw / 2, y - 0.4, color=P["orange"])
        d.text(x + bw / 2, 3.4, who, size=10.2, color=P["dim"])


diagram("12-three-doors", draw, w=10.4, h=2.95, ymax=29)
