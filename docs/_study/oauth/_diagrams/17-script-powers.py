"""CH17 1절 페이지에 끼어든 스크립트가 할 수 있는 네 가지 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 1.5, 45, 42, P["chip"])
    d.text(24, 40.6, "민지의 브라우저에 뜬 새싹농장 화면", size=11)
    d.box(4, 27, 16, 9, P["blue"])
    d.text(12, 31.5, "새싹농장의\n스크립트", size=10.5)
    d.box(4, 6, 16, 9, P["gray"])
    d.text(12, 10.5, "토큰을\n둔 곳", size=10.5)
    d.box(31, 4.5, 13, 33, P["brown"])
    d.text(37.5, 21, "끼어든\n스크립트", size=10.5)
    d.arrow(12, 26.5, 12, 15.6, color=P["edge"], lw=1.5, style="<|-|>")
    d.arrow(30.4, 10.5, 20.6, 10.5, color=P["orange"])
    d.text(25.5, 12.6, "읽는다", size=9.4)

    for y, h, name, fc in ((27.6, 11, "공격자의 서버", "brown"), (16.1, 9, "인가 서버", "purple"), (4, 9, "새싹농장 API", "green")):
        d.box(81, y, 17, h, P[fc])
        d.text(89.5, y + h / 2, name, size=10.5)

    def step(n, y, label):
        d.arrow(44.6, y, 80.4, y, color=P["orange"])
        d.ax.text(49.4, y, str(n), fontsize=8.5, color=P["bg"], ha="center", va="center", zorder=8, fontweight="bold",
                  bbox=dict(boxstyle="circle,pad=0.28", fc=P["orange"], ec="none"))
        d.text(65.4, y + 1.7, label, size=9.8)

    step(1, 35.4, "지금 있는 토큰을 보낸다")
    step(2, 30.6, "새 토큰이 생길 때마다 또 보낸다")
    step(3, 20.6, "숨은 창에서 새 코드를 받아 온다")
    step(4, 8.5, "그 자리에서 요청을 보낸다")


diagram("17-script-powers", draw, w=10.5, h=4.8, ymax=45)
