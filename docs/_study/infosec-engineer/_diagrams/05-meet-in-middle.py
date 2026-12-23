"""CH5 6절 중간 일치 공격: 앞에서 암호화한 값과 뒤에서 복호화한 값을 가운데서 맞춘다 (light/dark PNG)."""
from _common import diagram, plt

W, YMAX = 12, 37.5
# 값은 모양을 보이려고 정한 것이다. 양쪽에서 같은 값이 나온 줄이 진짜 키의 후보다
FRONT = [("후보 1", "4f 1c 88 …"), ("후보 2", "a0 3e 57 …"), ("후보 3", "7b d2 09 …"), ("…", "…")]
BACK = [("e3 61 5a …", "후보 1"), ("7b d2 09 …", "후보 2"), ("18 c4 f7 …", "후보 3"), ("…", "…")]
ROW, TOP = 5, 24.5


def draw(d):
    P, ax = d.P, d.ax

    def table(x, widths, rows, hot):
        for i, row in enumerate(rows):
            y, cx = TOP - ROW * i, x
            for w, s in zip(widths, row):
                ax.add_patch(plt.Rectangle((cx, y - ROW / 2), w, ROW, facecolor=P["brown"], edgecolor=P["edge"], lw=1.1, zorder=3))
                d.text(cx + w / 2, y, s, size=10.5)
                cx += w
            if i == hot:
                ax.add_patch(plt.Rectangle((x, y - ROW / 2), sum(widths), ROW, fill=False, edgecolor=P["orange"], lw=2.6, zorder=6))

    d.box(1, 14, 13, 6.5, P["green"])
    d.text(7.5, 17.25, "평문", size=11.5)
    d.box(86, 14, 13, 6.5, P["blue"])
    d.text(92.5, 17.25, "암호문", size=11.5)
    table(21, (10, 16), FRONT, 2)
    table(53, (16, 10), BACK, 1)
    d.text(26, 29.4, "첫째 키", size=10.5, color=P["dim"])
    d.text(39, 29.4, "암호화한 값", size=10.5, color=P["dim"])
    d.text(61, 29.4, "복호화한 값", size=10.5, color=P["dim"])
    d.text(74, 29.4, "둘째 키", size=10.5, color=P["dim"])
    d.text(34, 34.4, "후보 2의 56제곱 개로 암호화", size=12)
    d.text(66, 34.4, "후보 2의 56제곱 개로 복호화", size=12)
    d.path([(14.2, 17.25), (20.8, 17.25)], color=P["edge"])
    d.path([(85.8, 17.25), (79.2, 17.25)], color=P["edge"])
    d.path([(47.2, TOP - ROW * 2), (50, TOP - ROW * 2), (50, TOP - ROW), (52.8, TOP - ROW)], color=P["orange"], head=False, lw=2.4)
    d.text(50, 2.6, "같은 값이 나온 두 후보", size=11)
    d.path([(50, 4.4), (50, TOP - ROW * 2 - 0.4)], color=P["orange"], lw=1.6)


diagram("05-meet-in-middle", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
