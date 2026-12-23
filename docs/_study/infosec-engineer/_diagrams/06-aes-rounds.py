"""CH6 2절 AES-128의 라운드: 네 단계를 아홉 번 되풀이하고 마지막에는 MixColumns를 뺀다 (light/dark PNG)."""
from _common import diagram, plt

W, YMAX = 12.2, 50
XS = [14, 48, 83]                                  # 시작, 되풀이하는 라운드, 마지막 라운드
YS = [36.5, 27.5, 18.5, 9.5]                       # 네 단계의 자리
STEPS = ["SubBytes\n바이트 치환", "ShiftRows\n행 이동", "MixColumns\n열 섞기", "AddRoundKey\n라운드 키 더하기"]


def draw(d):
    P, ax = d.P, d.ax

    def step(x, y, s, color="purple", ec=None):
        d.box(x - 10.5, y - 3.1, 21, 6.2, P[color], ec=ec, lw=2.4 if ec else 1.4)
        d.text(x, y, s, size=10.5)

    def down(x, y1, y2):
        d.path([(x, y1), (x, y2)], color=P["edge"])

    d.box(XS[0] - 10.5, 33.4, 21, 6.2, P["green"])
    d.text(XS[0], 36.5, "평문 16바이트", size=10.5)
    step(XS[0], 23, STEPS[3], "gray")
    down(XS[0], 33.3, 26.4)
    d.text(XS[0], 17.4, "라운드 키 0", size=9.5, color=P["dim"])

    for x, title in ((XS[1], "1라운드 ~ 9라운드"), (XS[2], "10라운드(마지막)")):
        d.box(x - 14, 2.6, 28, 45.6, P["chip"])
        d.text(x, 44.6, title, size=12, weight="bold")
    for x, last in ((XS[1], False), (XS[2], True)):
        for i, (y, s) in enumerate(zip(YS, STEPS)):
            if last and i == 2:
                ax.add_patch(plt.Rectangle((x - 10.5, y - 3.1), 21, 6.2, fill=False, edgecolor=P["orange"], lw=1.8, ls=(0, (4, 3)), zorder=5))
                d.text(x, y, "MixColumns가 없다", size=10.5, color=P["orange"])
            else:
                step(x, y, s, "gray" if i == 3 else "purple", P["accent"] if i == 2 else None)
            if i < 3:
                down(x, y - 3.2, YS[i + 1] + 3.2)
    # 첫 라운드 키 더하기에서 되풀이로, 되풀이에서 마지막으로 넘어간다
    d.path([(XS[0] + 10.6, 23), (29.5, 23), (29.5, YS[0]), (XS[1] - 10.6, YS[0])])
    d.path([(XS[1] + 10.6, YS[3]), (65.6, YS[3]), (65.6, YS[0]), (XS[2] - 10.6, YS[0])])
    d.box(XS[0] - 10.5, 6.4, 21, 6.2, P["blue"])
    d.text(XS[0], 9.5, "암호문 16바이트", size=10.5)
    d.path([(XS[2], YS[3] - 3.2), (XS[2], 0.9), (XS[0], 0.9), (XS[0], 6.3)])


diagram("06-aes-rounds", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
