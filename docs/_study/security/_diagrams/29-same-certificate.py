"""CH31 3절 인증서 하나를 나눠 쓸 때와 기기마다 다를 때 (light/dark PNG)."""
from _common import diagram


def side(d, x0, title, devices, server, questions):
    P = d.P
    d.text(x0 + 23.0, 31.0, title, size=11.4, weight="bold")
    for i, (name, cert, color, result) in enumerate(devices):
        y = 20.2 - i * 9.0
        cy = y + 3.5
        d.box(x0, y, 18.6, 7.0, P[color])
        d.text(x0 + 9.3, cy + 1.35, name, size=10.2)
        d.text(x0 + 9.3, cy - 1.35, cert, size=9.4)
        attack = color == "brown"
        blocked = result == "막힘"
        d.arrow(x0 + 19.0, cy, x0 + (26.6 if blocked else 29.4), cy,
                color=P["orange"] if attack or blocked else P["accent"], ls="--" if blocked else "-")
        if blocked:
            d.ax.plot([x0 + 27.6] * 2, [cy - 1.7, cy + 1.7], color=P["accent"], lw=3.2, zorder=5)
        d.text(x0 + 23.6, cy + 1.7, result, size=9.6)
    d.box(x0 + 29.8, 2.2, 16.0, 25.0, P["blue"])
    d.text(x0 + 37.8, 23.8, server, size=10.8, weight="bold")
    for k, q in enumerate(questions):
        d.text(x0 + 37.8, (13.2 if len(questions) == 1 else 17.0 - k * 7.6), q, size=10)


def draw(d):
    side(d, 1.2, "모두 같은 인증서를 쓸 때", [
        ("설치한 기지국", "인증서 1", "gray", "통과"),
        ("잃어버린 기지국", "인증서 1", "gray", "통과"),
        ("공격자가 만든 기기", "복사한 인증서 1", "brown", "통과"),
    ], "KT 통신망", ("맞는\n인증서인가?",))
    d.ax.plot([50, 50], [1.6, 30], color=d.P["edge"], lw=1.0, ls=":")
    side(d, 52.6, "단말기마다 인증서가 다를 때", [
        ("민지의 단말기", "인증서 1", "gray", "통과"),
        ("잃어버린 단말기", "인증서 2", "gray", "막힘"),
        ("공격자가 만든 기기", "복사한 인증서 2", "brown", "막힘"),
    ], "새싹농장 API", ("맞는\n인증서인가?", "잃어버렸다고\n적힌 것은\n아닌가?"))


diagram("29-same-certificate", draw, w=11.6, h=3.8, ymax=33)
