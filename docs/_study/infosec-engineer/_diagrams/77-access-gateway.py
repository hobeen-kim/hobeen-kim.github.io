"""CH77 5절 접근제어 솔루션을 놓는 세 자리: 에이전트, 게이트웨이, 스니핑 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 45
W = 31.4
TITLES = ["에이전트", "게이트웨이", "스니핑"]


def node(d, cx, y, w, h, label, color, ec=None):
    d.box(cx - w / 2, y, w, h, d.P[color], ec=d.P[ec] if ec else None, lw=2.4 if ec else 1.2)
    d.text(cx, y + h / 2, label, size=SIZE)


def draw(d):
    P = d.P
    for i, title in enumerate(TITLES):
        x = 1.0 + i * (W + 1.9)
        cx = x + W / 2
        d.box(x, 1.0, W, 43.0, P["chip"])
        d.text(cx, 40.4, title, size=SIZE + 1, weight="bold")
        node(d, cx, 30.4, 20, 6.0, "앱과 직원", "gray")
        if title == "에이전트":
            d.arrow(cx, 30.0, cx, 17.8)
            d.box(cx - 12, 3.4, 24, 14.0, P["green"])
            d.text(cx, 14.6, "db", size=SIZE, weight="bold")
            node(d, cx, 5.0, 18, 6.4, "에이전트", "bg", "accent")
        elif title == "게이트웨이":
            d.arrow(cx, 30.0, cx, 25.4)
            node(d, cx, 18.6, 20, 6.4, "게이트웨이", "bg", "accent")
            d.arrow(cx, 18.2, cx, 10.4)
            node(d, cx, 3.4, 20, 6.6, "db", "green")
        else:
            lx = x + 9.6
            d.arrow(lx, 30.0, lx, 25.0)
            node(d, lx, 19.0, 14, 5.6, "스위치", "bg")
            d.arrow(lx, 18.6, lx, 10.4)
            node(d, lx, 3.4, 14, 6.6, "db", "green")
            d.path([(lx + 7.2, 21.8), (x + 24.8, 21.8), (x + 24.8, 10.6)], color=P["dim"], ls="--", lw=1.6)
            d.text(x + 24.4, 24.0, "복사본", size=SIZE - 1, color=P["dim"])
            node(d, x + 24.8, 3.4, 11.4, 6.6, "감사\n장비", "bg", "accent")


diagram("77-access-gateway", draw, w=10.4, h=YMAX * 0.1, ymax=YMAX)
