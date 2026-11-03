"""23장 6절: 암호화는 키로 되돌릴 수 있고, 해시는 되돌릴 수 없으며 솔트를 섞어 계산한다."""
from _common import diagram

MONO = ["Menlo", "Apple SD Gothic Neo"]


def mono(d, x, y, s, size=8.4, color=None, ha="center"):
    d.ax.text(x, y, s, fontsize=size, family=MONO, color=color or d.P["text"],
              ha=ha, va="center", zorder=5)


def group(d, x, y, w, h, title):
    P = d.P
    d.box(x, y, w, h, P["gray"], lw=1.0)
    d.ax.patches[-1].set_zorder(0.1)
    d.text(x + 1.5, y + h - 2.4, title, size=10, weight="bold", ha="left")


def draw(d):
    P = d.P
    d.fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)

    # 암호화 (양방향)
    group(d, 1, 25, 98, 22, "암호화: 키로 잠그고 같은 키로 연다 (양방향)")
    d.box(3, 29, 16, 6, P["chip"], ec=P["edge"], lw=1.0)
    mono(d, 11, 32, "920101-1234567", size=8.2)
    d.box(23, 29, 14, 6, P["blue"])
    d.text(30, 32, "암호화", size=9)
    d.box(41, 29, 21, 6, P["chip"], ec=P["edge"], lw=1.0)
    mono(d, 51.5, 32, "FE8D2E7D3BE6F317...", size=8.2)
    d.box(66, 29, 14, 6, P["blue"])
    d.text(73, 32, "복호화", size=9)
    d.box(84, 29, 14, 6, P["chip"], ec=P["accent"], lw=1.4)
    mono(d, 91, 32, "920101-1234567", size=7.6)
    for x1, x2 in ((19.2, 22.8), (37.2, 40.8), (62.2, 65.8), (80.2, 83.8)):
        d.arrow(x1, 32, x2, 32, lw=1.6)
    d.box(45.5, 38.5, 12, 4.4, P["brown"], ec=P["orange"], lw=1.3)
    d.text(51.5, 40.7, "키", size=9, color=P["orange"])
    d.arrow(45.3, 40.0, 33.5, 35.3, color=P["orange"], lw=1.2)
    d.arrow(57.7, 40.0, 69.5, 35.3, color=P["orange"], lw=1.2)
    d.text(11, 27.0, "평문", size=7.8, color=P["dim"])
    d.text(51.5, 27.0, "암호문", size=7.8, color=P["dim"])
    d.text(91, 27.0, "다시 평문", size=7.8, color=P["dim"])

    # 해시 (단방향)
    group(d, 1, 1, 98, 22, "해시: 되돌릴 수 없다 (단방향)")
    d.box(3, 11.5, 16, 5, P["chip"], ec=P["edge"], lw=1.0)
    mono(d, 11, 14, "kim1234", size=8.2)
    d.text(11, 9.6, "+", size=10)
    d.box(3, 3, 16, 5, P["brown"], ec=P["orange"], lw=1.2)
    d.text(11, 5.5, "솔트(사용자마다 무작위)", size=7.6)
    d.box(24, 6.5, 16, 7, P["blue"])
    d.text(32, 10, "느린 해시\n(bcrypt, 비용 12)", size=8.4)
    d.arrow(19.2, 14, 23.8, 11.5, lw=1.5)
    d.arrow(19.2, 5.5, 23.8, 8.5, lw=1.5)
    d.arrow(40.2, 10, 44.3, 10, lw=1.6)

    # 결과 문자열: 알고리즘·비용 | 솔트 | 해시
    r = d.fig.canvas.get_renderer()
    inv = d.ax.transData.inverted()
    widths = []
    for n in (20, 40):  # 두 길이의 차이로 글자 폭을 재서 앞뒤 여백을 없앤다
        probe = d.ax.text(0, 0, "M" * n, fontsize=8.0, family=MONO)
        bb = probe.get_window_extent(renderer=r)
        widths.append(inv.transform((bb.x1, 0))[0] - inv.transform((bb.x0, 0))[0])
        probe.remove()
    cw = (widths[1] - widths[0]) / 20
    parts = [("$2b$12$", P["dim"], "알고리즘·비용"),
             ("icHES20aw5riqdKsDD9LbO", P["orange"], "솔트 22자"),
             ("uGO.Jeu8Sm5krK4tP.Vjh6yNdTIYC3y", P["accent"], "해시 31자")]
    full = "".join(t for t, _, _ in parts)
    total = len(full) * cw
    d.box(44.5, 7.3, total + 3.0, 5.4, P["chip"], ec=P["accent"], lw=1.4)
    x0 = 46.0
    d.ax.text(x0, 10, full, fontsize=8.0, family=MONO, color=P["text"], ha="left",
              va="center", zorder=5)
    pos = 0
    for text, color, label in parts:
        a = x0 + pos * cw + 0.25
        b = x0 + (pos + len(text)) * cw - 0.25
        d.ax.plot([a, a, b, b], [6.6, 6.0, 6.0, 6.6], color=color, lw=1.3, zorder=5)
        d.text((a + b) / 2, 4.3, label, size=7.6, color=color)
        pos += len(text)
    # 되돌릴 수 없음
    d.arrow(60, 13.0, 18.0, 17.2, color=P["orange"], lw=1.2, ls="--", rad=0.18)
    d.text(80, 16.6, "해시에서 원래 비밀번호를\n거꾸로 계산할 수 없다", size=7.8, color=P["orange"])


diagram("23-hash-vs-encryption", draw, w=12, h=5.0, xmax=100, ymax=48)
