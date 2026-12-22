"""CH06 1절 주소에 토큰을 실을 때와 코드를 실을 때 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def panel(x, title, value, color, seen, tail):
        d.box(x, 2, 45, 44, P["chip"])
        d.text(x + 22.5, 42.6, title, size=11.5)
        d.box(x + 3, 33.5, 39, 5.4, P["bg"], ec=color, lw=1.6)
        d.text(x + 22.5, 36.2, value, size=10.5)
        for i, name in enumerate(("방문 기록", "접속 기록\n(서버, 프록시)", "페이지에 붙은\n바깥 스크립트")):
            cx = x + 8.5 + i * 14
            d.arrow(cx, 33.2, cx, 27.6, color=P["edge"], lw=1.4)
            d.box(cx - 6.2, 20.4, 12.4, 6.8, P["gray"])
            d.text(cx, 23.8, name, size=9.2)
        d.text(x + 22.5, 16.2, seen, size=10.5, color=P["dim"])
        d.arrow(x + 22.5, 14.2, x + 22.5, 11.2, color=color)
        d.box(x + 6, 4, 33, 6.8, P["bg"], ec=color, lw=1.6)
        d.text(x + 22.5, 7.4, tail, size=10.5)

    panel(2, "주소에 토큰을 실으면", "/callback?access_token=eyJ...", P["orange"],
          "토큰을 본 사람이 있다면", "바로 API를 부를 수 있다")
    panel(53, "주소에 코드를 실으면", "/callback?code=df08f8cc...", P["accent"],
          "코드를 본 사람이 있다면", "60초 안에, 한 번만,\n받기로 한 앱만 쓸 수 있다")


diagram("06-why-code", draw, w=10.5, h=5.0, ymax=48)
