"""CH17 3절 같은 사이트의 다른 오리진과 다른 사이트에서 보낸 요청에 Strict 쿠키가 실리는지 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 2, 64, 34, P["chip"])
    d.text(33.5, 33.2, "사이트: saessak.example", size=11.5)
    d.box(4.5, 14, 25, 12, P["blue"])
    d.text(17, 21.6, "farm.saessak.example", size=10.5)
    d.text(17, 17.6, "(Strict 세션 쿠키의 주인)", size=9.2)
    d.box(43, 20, 20, 8, P["green"])
    d.text(53, 24, "api.saessak.example", size=10)
    d.box(43, 6, 20, 8, P["purple"])
    d.text(53, 10, "auth.saessak.example", size=10)
    d.box(77, 15.5, 21, 9, P["brown"])
    d.text(87.5, 20, "attacker.example", size=10)

    d.arrow(42.6, 23.6, 30.2, 21.6, color=P["orange"])
    d.arrow(42.6, 10.6, 30.2, 16.4, color=P["orange"])
    d.text(36.4, 26.0, "쿠키가 실린다", size=10, color=P["orange"])
    d.text(34.6, 9.4, "쿠키가 실린다", size=10, color=P["orange"])
    d.arrow(76.6, 18.4, 30.2, 18.4, color=P["edge"], ls="--")
    d.ax.text(71.2, 21.2, "쿠키가\n안 실린다", fontsize=10, color=P["dim"], ha="center", va="center", zorder=6)


diagram("17-site-origin", draw, w=10.5, h=4.0, ymax=38)
