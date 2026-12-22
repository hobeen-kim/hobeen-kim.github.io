"""Storm-0501이 사무실 망에서 클라우드로 넘어간 길: 첫째 동기화 서버에서는 막히고 둘째에서 넘어갔다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax

    def badge(x, y, n):
        ax.text(x, y, str(n), fontsize=8.4, color=P["bg"], ha="center", va="center", zorder=8, fontweight="bold",
                bbox=dict(boxstyle="circle,pad=0.3", fc=P["orange"], ec="none"))

    d.box(1.5, 2.6, 41.5, 33.4, P["gray"])
    d.text(22, 38.4, "사무실 쪽 망", size=11.6, weight="bold")
    d.box(70, 2.6, 28.5, 33.4, P["gray"])
    d.text(84.2, 38.4, "클라우드", size=11.6, weight="bold")

    d.box(4, 23.6, 11, 8.6, P["brown"])
    d.text(9.5, 27.9, "공격자", size=10.4)
    for y, name in ((23.6, "첫째 망의\n동기화 서버"), (6.6, "둘째 망의\n동기화 서버")):
        d.box(24, y, 16.4, 8.6, P["brown"])
        d.text(32.2, y + 4.3, name, size=10.4)
    d.box(73, 23.6, 22.6, 8.6, P["purple"], ec=P["accent"], lw=2.2)
    d.text(84.3, 27.9, "관리자 계정들\n(다중 인증 있음)", size=10.4)
    d.box(73, 6.6, 22.6, 8.6, P["purple"], ec=P["orange"], lw=2.2)
    d.text(84.3, 10.9, "관리자 계정 하나\n(다중 인증 없음)", size=10.4)

    d.arrow(15.4, 27.9, 23.4, 27.9, color=P["orange"])
    badge(19.2, 30.6, 1)
    d.arrow(40.9, 27.9, 63.8, 27.9, color=P["orange"])
    ax.plot([64.8, 64.8], [23.8, 32.0], color=P["accent"], lw=3.4, solid_capstyle="round", zorder=5)
    badge(47.4, 30.8, 2)
    d.text(56.2, 30.9, "로그인이 막힌다", size=10)
    d.arrow(32.2, 23.0, 32.2, 15.9, color=P["orange"])
    badge(29.2, 19.4, 3)
    d.text(34.2, 19.4, "옆 망으로", size=10, ha="left")
    d.arrow(40.9, 10.9, 72.3, 10.9, color=P["orange"])
    badge(46.0, 13.8, 4)
    d.text(58.4, 14.9, "비밀번호를 바꾸면\n서버가 건네준다", size=10)


diagram("17-office-to-cloud", draw, w=10.4, h=4.1, ymax=41)
