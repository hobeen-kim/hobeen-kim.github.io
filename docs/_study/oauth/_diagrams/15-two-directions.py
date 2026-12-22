"""CH15 3절 로그인 CSRF와 코드 주입의 방향 견주기 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def panel(x, title, code, code_fc, browser, browser_fc, result):
        cx = x + 22.5
        d.box(x, 1.5, 45, 45.5, P["chip"])
        d.text(cx, 43.6, title, size=11.5)
        d.box(cx - 13, 34.4, 26, 5.4, P[code_fc])
        d.text(cx, 37.1, code, size=10.5)
        d.arrow(cx, 34.0, cx, 28.2, color=P["orange"])
        d.box(cx - 13, 21.2, 26, 6.6, P[browser_fc])
        d.text(cx, 24.5, browser, size=10.5)
        d.arrow(cx, 20.8, cx, 15.0)
        d.box(cx - 19, 4.4, 38, 10.2, P["blue"])
        d.text(cx, 9.5, result, size=10.5)

    panel(2, "로그인 CSRF", "공격자의 코드", "brown", "민지의 브라우저", "gray",
          "수확일지\n민지가 공격자의 계정을 쓴다")
    panel(53, "코드 주입", "민지의 코드", "gray", "공격자의 브라우저", "brown",
          "수확일지\n공격자가 민지의 계정을 쓴다")


diagram("15-two-directions", draw, w=10.0, h=4.7, ymax=48.5)
