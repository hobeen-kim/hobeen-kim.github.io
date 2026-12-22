"""CH22 3절 연결이 남으면 옛 비밀번호와 새 비밀번호가 모두 통하는 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    ax.plot([50, 50], [1.5, 38], color=P["edge"], lw=1.0, ls=":")

    def side(x, title, linked):
        d.text(x + 23, 37, title, size=10.8)
        for y, typed in ((27, "새 비밀번호"), (9, "옛 비밀번호")):
            d.box(x, y - 3.2, 12.5, 6.4, P["gray"])
            d.text(x + 6.25, y, typed, size=10)
        d.box(x + 18, 23.2, 16, 7.6, P["purple"])
        d.text(x + 26, 27, "Keycloak의\nArgon2 해시", size=10)
        d.arrow(x + 13.2, 27, x + 17.4, 27)
        d.arrow(x + 34.8, 27, x + 39.4, 27)
        d.text(x + 43, 27, "통과", size=10.6, color=P["accent"], weight="bold")
        d.box(x + 18, 5.2, 16, 7.6, P["brown"] if linked else "none")
        tone = P["orange"] if linked else P["edge"]
        if not linked:
            ax.patches[-1].set_linestyle((0, (4, 3)))
        d.text(x + 26, 9, "회원 DB의\nbcrypt 해시" if linked else "회원 DB에\n묻지 않는다", size=10,
               color=P["text"] if linked else P["dim"])
        for a, b in ((13.2, 17.4), (34.8, 39.4)):
            d.arrow(x + a, 9, x + b, 9, color=tone, lw=2.4 if linked else 1.5, ls="-" if linked else "--")
        d.text(x + 43, 9, "통과" if linked else "막힌다", size=10.6, weight="bold",
               color=P["orange"] if linked else P["dim"])

    side(1.5, "연결이 남아 있을 때", True)
    side(52.5, "연결을 지웠을 때", False)


diagram("22-two-doors", draw, w=10.8, h=3.9, ymax=39.5)
