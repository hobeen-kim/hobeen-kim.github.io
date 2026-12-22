"""CH01 5절 비밀번호를 넘길 때와 토큰을 줄 때 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def panel(x0, title, holds, color):
        d.box(x0, 1.5, 46, 47, P["chip"])
        d.text(x0 + 23, 45.2, title, size=11.5)
        d.box(x0 + 15, 34, 16, 7, P["gray"])
        d.text(x0 + 23, 37.5, "민지", size=11)
        d.box(x0 + 2.5, 11.5, 16, 7.5, P["blue"])
        d.text(x0 + 10.5, 15.25, "수확일지", size=11)
        d.box(x0 + 27.5, 11.5, 16, 7.5, P["green"])
        d.text(x0 + 35.5, 15.25, "새싹농장", size=11)
        d.text(x0 + 23, 5.6, holds, size=10.5, color=color)

    a, b = 2, 52
    panel(a, "비밀번호를 넘길 때", "수확일지가 쥔 것: 계정 전체", P["orange"])
    d.arrow(a + 20, 33.6, a + 12, 19.6, color=P["orange"], lw=2.2)
    d.text(a + 9.4, 27.2, "1. 비밀번호", size=10.5)
    d.arrow(a + 18.8, 15.25, a + 27.2, 15.25, color=P["orange"], lw=2.2)
    d.text(a + 23, 21.6, "2. 비밀번호", size=10.5)

    panel(b, "토큰을 줄 때", "수확일지가 쥔 것: 작업 기록 보기", P["accent"])
    d.arrow(b + 26, 33.6, b + 34, 19.6, color=P["accent"], lw=2.2)
    d.text(b + 37.2, 27.2, "1. 비밀번호와\n허락", size=10.5)
    d.arrow(b + 27.2, 17, b + 18.8, 17, color=P["accent"], lw=2.2, ls="--")
    d.text(b + 23, 21.6, "2. 토큰을 준다", size=10.5)
    d.arrow(b + 18.8, 13.4, b + 27.2, 13.4, color=P["accent"], lw=2.2)
    d.text(b + 23, 9.6, "3. 토큰을 낸다", size=10.5)


diagram("01-password-vs-token", draw, w=10.5, h=5.2, ymax=50)
